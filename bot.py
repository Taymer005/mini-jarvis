"""mini-jarvis: a private Telegram AI assistant with long-term memory.

Everything runs locally: the LLM via Ollama, the memory in SQLite.
Set BOT_TOKEN, then: python bot.py
"""

import asyncio
import base64
import io
import logging
import os
import re
import time

import memory
import reminders as reminders_mod
import voice as voice_mod
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import BufferedInputFile, Message
from llm import available as llm_available
from llm import chat, known_models, set_model, vision_chat

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("jarvis")

dp = Dispatcher()
conn = memory.connect()

FACT_PATTERN = re.compile(
    r"\b(?:my name is|меня зовут|i live in|я живу в|i work as|i like|i hate)\b(.{0,80})", re.IGNORECASE
)

HELP_TEXT = (
    "<b>Jarvis — your private assistant. Everything stays on this machine.</b>\n\n"
    "Just talk to me, send voice messages or photos.\n\n"
    "<b>Commands</b>\n"
    "/remind 10m drink water — set a reminder (s/m/h/d)\n"
    "/reminders — list pending reminders\n"
    "/summary — summarize recent conversation\n"
    "/model — show or switch the local model\n"
    "/stats — what I remember about you\n"
    "/export — download your data as JSON\n"
    "/forget — wipe my memory of you"
)


def extract_facts(text: str) -> list[str]:
    return [m.group(1).strip() for m in FACT_PATTERN.finditer(text)]


@dp.message(CommandStart())
async def start(message: Message) -> None:
    if not llm_available():
        await message.answer("Ollama is not reachable. Start it first: `ollama serve`")
        return
    await message.answer(HELP_TEXT, parse_mode="HTML")


@dp.message(Command("help"))
async def help_cmd(message: Message) -> None:
    await message.answer(HELP_TEXT, parse_mode="HTML")


@dp.message(Command("remind"))
async def remind(message: Message) -> None:
    parsed = reminders_mod.parse_remind_command(message.text or "")
    if parsed is None:
        await message.answer("Usage: /remind 10m drink water (units: s, m, h, d)")
        return
    duration, text = parsed
    due = time.time() + duration
    memory.add_reminder(conn, message.chat.id, text, due)
    await message.answer(f"⏰ Will remind you in {reminders_mod.format_due(due, time.time())}: {text}")


@dp.message(Command("reminders"))
async def list_reminders(message: Message) -> None:
    pending = memory.pending_reminders(conn, message.chat.id)
    if not pending:
        await message.answer("No pending reminders.")
        return
    now = time.time()
    lines = [f"• {t} — in {reminders_mod.format_due(due, now)}" for t, due in pending]
    await message.answer("\n".join(lines))


@dp.message(Command("summary"))
async def summary_cmd(message: Message) -> None:
    if not llm_available():
        await message.answer("Ollama is not reachable. Start it first: `ollama serve`")
        return
    history = memory.recent(conn, message.chat.id, limit=40)
    if len(history) < 3:
        await message.answer("Not enough conversation yet to summarize.")
        return
    await message.answer("Summarizing…")
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    try:
        reply = await asyncio.to_thread(
            chat,
            [{"role": "user", "content": f"Summarize this conversation in 5 compact bullet points:\n\n{transcript}"}],
            [],
            [],
        )
    except Exception as exc:
        log.error("Summary call failed: %s", exc)
        reply = "The local model failed. Is Ollama running?"
    await message.answer(reply[:4000])


@dp.message(Command("model"))
async def model_cmd(message: Message) -> None:
    from llm import MODEL

    args = (message.text or "").split(maxsplit=1)
    if len(args) == 1:
        installed = known_models()
        listing = "\n".join(f"• {m}" for m in installed[:15]) or "(Ollama unreachable)"
        await message.answer(f"Current model: <b>{MODEL}</b>\n\nInstalled:\n{listing}", parse_mode="HTML")
        return
    name = args[1].strip()
    if known_models() and not any(m == name or m.split(":")[0] == name for m in known_models()):
        await message.answer(f"Model {name} is not pulled. Run: ollama pull {name}")
        return
    set_model(name)
    await message.answer(f"Switched to {name}.")


@dp.message(Command("stats"))
async def stats_cmd(message: Message) -> None:
    s = memory.stats(conn, message.chat.id)
    await message.answer(
        f"📊 Messages: {s['messages']} · Facts: {s['facts']} · Pending reminders: {s['reminders']}"
    )


@dp.message(Command("forget"))
async def forget(message: Message) -> None:
    memory.forget(conn, message.chat.id)
    await message.answer("Done. I remember nothing about you.")


@dp.message(Command("export"))
async def export(message: Message) -> None:
    data = memory.export_user_data(conn, message.chat.id).encode()
    await message.answer_document(BufferedInputFile(data, filename="jarvis-data.json"))


async def answer_with_llm(message: Message, text: str) -> None:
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


@dp.message(F.photo)
async def photo(message: Message, bot: Bot) -> None:
    if not llm_available():
        await message.answer("Ollama is not reachable. Start it first: `ollama serve`")
        return
    caption = message.caption or "Describe this photo."
    await bot.send_chat_action(message.chat.id, "typing")
    src = await bot.get_file(message.photo[-1].file_id)
    buf = io.BytesIO()
    await bot.download_file(src.file_path, buf)
    image_b64 = base64.b64encode(buf.getvalue()).decode()
    try:
        reply = await asyncio.to_thread(vision_chat, image_b64, caption, memory.facts(conn, message.chat.id))
    except Exception as exc:
        log.error("Vision call failed: %s", exc)
        reply = "Could not analyse the photo. Is the vision model pulled? Try: ollama pull llava:7b"
    memory.save_message(conn, message.chat.id, "user", f"[photo] {caption}")
    memory.save_message(conn, message.chat.id, "assistant", reply)
    await message.answer(reply[:4000])


@dp.message(F.voice | F.audio_note | F.audio)
async def voice_message(message: Message, bot: Bot) -> None:
    if not voice_mod.available():
        await message.answer(
            "Voice needs the optional speech extra:\n"
            "pip install -r requirements-voice.txt\n(and ffmpeg installed on the machine)"
        )
        return
    await bot.send_chat_action(message.chat.id, "typing")
    src = await bot.get_file(message.voice.file_id if message.voice else (message.audio_note or message.audio).file_id)
    buf = io.BytesIO()
    await bot.download_file(src.file_path, buf)
    try:
        text = await asyncio.to_thread(voice_mod.transcribe, buf.getvalue())
    except Exception as exc:
        log.error("STT failed: %s", exc)
        await message.answer("Could not transcribe that. Is ffmpeg installed?")
        return
    if not text:
        await message.answer("I heard nothing.")
        return
    await answer_with_llm(message, text)


@dp.message(F.text)
async def talk(message: Message) -> None:
    await answer_with_llm(message, message.text or "")


async def reminder_worker(bot: Bot) -> None:
    while True:
        for reminder_id, chat_id, text in memory.due_reminders(conn, time.time()):
            memory.finish_reminder(conn, reminder_id)
            try:
                await bot.send_message(chat_id, f"⏰ Reminder: {text}")
            except Exception as exc:
                log.warning("Could not deliver reminder %s: %s", reminder_id, exc)
        await asyncio.sleep(15)


async def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("Set the BOT_TOKEN environment variable (get one from @BotFather).")
    bot = Bot(BOT_TOKEN)
    await bot.delete_webhook(drop_pending_updates=True)
    asyncio.create_task(reminder_worker(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
