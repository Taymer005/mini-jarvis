"""mini-jarvis: a private Telegram AI assistant with long-term memory.

Everything runs locally: the LLM via Ollama, the memory in SQLite.
Set BOT_TOKEN, then: python bot.py
"""

import asyncio
import logging
import os
import re

import memory
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from llm import available as llm_available
from llm import chat

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("jarvis")

dp = Dispatcher()
conn = memory.connect()

FACT_PATTERN = re.compile(
    r"\b(?:my name is|меня зовут|i live in|я живу в|i work as|i like|i hate)\b(.{0,80})", re.IGNORECASE
)


def extract_facts(text: str) -> list[str]:
    return [f"{m.group(1).strip()}" for m in FACT_PATTERN.finditer(text)]


@dp.message(CommandStart())
async def start(message: Message) -> None:
    if not llm_available():
        await message.answer("Ollama is not reachable. Start it first: `ollama serve`")
        return
    await message.answer(
        "Jarvis at your service. Everything stays on this machine.\n"
        "Commands: /forget — wipe my memory of you, /export — download your data."
    )


@dp.message(Command("forget"))
async def forget(message: Message) -> None:
    memory.forget(conn, message.chat.id)
    await message.answer("Done. I remember nothing about you.")


@dp.message(Command("export"))
async def export(message: Message) -> None:
    data = memory.export_user_data(conn, message.chat.id)
    await message.answer(f"<pre>{data[:4000]}</pre>" if len(data) < 4000 else "Too large for chat; check jarvis.db on disk.")


@dp.message(F.text)
async def talk(message: Message) -> None:
    text = message.text or ""
    if not llm_available():
        await message.answer("Ollama is not reachable. Start it first: `ollama serve`")
        return

    memory.save_message(conn, message.chat.id, "user", text)
    for fact in extract_facts(text):
        memory.remember_fact(conn, message.chat.id, fact)

    history = memory.recent(conn, message.chat.id, limit=10)
    relevant = memory.recall(conn, message.chat.id, text)
    known = memory.facts(conn, message.chat.id)

    try:
        reply = await asyncio.to_thread(chat, history, relevant, known)
    except Exception as exc:
        log.error("LLM call failed: %s", exc)
        reply = "The local model failed. Is Ollama running with the right model pulled?"

    memory.save_message(conn, message.chat.id, "assistant", reply)
    await message.answer(reply[:4000] or "…")


async def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("Set the BOT_TOKEN environment variable (get one from @BotFather).")
    await Bot(BOT_TOKEN).delete_webhook(drop_pending_updates=True)
    await dp.start_polling(Bot(BOT_TOKEN))


if __name__ == "__main__":
    asyncio.run(main())
