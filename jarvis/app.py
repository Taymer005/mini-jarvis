"""App wiring: dispatcher, workers, entry point."""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from . import db, handlers, llm
from .config import Config, load

log = logging.getLogger("jarvis.app")


async def reminder_worker(bot: Bot, conn, cfg: Config) -> None:
    import time

    from . import i18n

    while True:
        for reminder_id, chat_id, text in db.due_reminders(conn, time.time()):
            db.finish_reminder(conn, reminder_id)
            try:
                await bot.send_message(chat_id, i18n.t(db.get_lang(conn, chat_id), "reminder_push", text=text))
            except Exception as exc:
                log.warning("Could not deliver reminder %s: %s", reminder_id, exc)
        await asyncio.sleep(15)


async def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    cfg = load()
    llm.bind_model(cfg)
    conn = db.connect(cfg.db_path)

    bot = Bot(cfg.bot_token)
    dp = Dispatcher()
    dp["cfg"] = cfg
    dp["conn"] = conn
    dp.include_router(handlers.router)

    await bot.delete_webhook(drop_pending_updates=True)
    asyncio.create_task(reminder_worker(bot, conn, cfg))
    asyncio.create_task(_warmup(cfg))
    await dp.start_polling(bot)


async def _warmup(cfg: Config) -> None:
    try:
        await asyncio.to_thread(llm.warmup, cfg)
    except Exception as exc:
        log.debug("Warmup skipped: %s", exc)


def main() -> None:
    asyncio.run(run())
