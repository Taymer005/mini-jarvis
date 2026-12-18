"""All Telegram handlers. Config and DB are injected by aiogram workflow data."""

import asyncio
import base64
import io
import logging
import re
import time

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import BufferedInputFile, Message

from . import db, i18n
from . import llm
from . import reminders as reminders_mod
from . import speech
from .config import Config

log = logging.getLogger("jarvis.handlers")
router = Router()

FACT_PATTERN = re.compile(
    r"\b(?:my name is|меня зовут|i live in|я живу в|i work as|i like|i hate)\b(.{0,80})", re.IGNORECASE
)


def extract_facts(text: str) -> list[str]:
    return [m.group(1).strip() for m in FACT_PATTERN.finditer(text)]


def user_lang(conn, message: Message, text: str | None = None) -> str:
    if text is None:
        return db.get_lang(conn, message.chat.id)
    lang = i18n.detect_lang(text)
    db.set_lang(conn, message.chat.id, lang)
    return lang


@router.message(CommandStart())
@router.message(Command("help"))
async def greet(message: Message, conn, cfg: Config) -> None:
    if not llm.available(cfg):
        await message.answer(i18n.t(user_lang(conn, message), "ollama_down"))
        return
    await message.answer(i18n.t(user_lang(conn, message), "greeting"), parse_mode="HTML")


@router.message(Command("lang"))
async def lang_cmd(message: Message, conn) -> None:
    args = (message.text or "").split(maxsplit=1)
    lang = args[1].strip().lower() if len(args) > 1 else ""
    if lang not in ("ru", "en"):
        await message.answer("⌨ /lang ru · /lang en")
        return
    db.set_lang(conn, message.chat.id, lang)
    await message.answer(i18n.t(lang, "lang_set"))


@router.message(Command("remind"))
async def remind(message: Message, conn) -> None:
    lang = user_lang(conn, message)
    parsed = reminders_mod.parse_remind_command(message.text or "")
    if parsed is None:
        await message.answer(i18n.t(lang, "remind_usage"))
        return
    duration, text = parsed
    due = time.time() + duration
    db.add_reminder(conn, message.chat.id, text, due)
    await message.answer(i18n.t(lang, "remind_set", when=reminders_mod.format_due(due, time.time()), text=text))


@router.message(Command("reminders"))
async def list_reminders(message: Message, conn) -> None:
    lang = user_lang(conn, message)
    pending = db.pending_reminders(conn, message.chat.id)
    if not pending:
        await message.answer(i18n.t(lang, "reminders_empty"))
        return
    now = time.time()
    lines = [i18n.t(lang, "reminders_line", text=t, when=reminders_mod.format_due(due, now)) for t, due in pending]
    await message.answer("\n".join(lines))


@router.message(Command("summary"))
async def summary_cmd(message: Message, conn, cfg: Config) -> None:
    lang = user_lang(conn, message)
    if not llm.available(cfg):
        await message.answer(i18n.t(lang, "ollama_down"))
        return
    history = db.recent(conn, message.chat.id, limit=40)
    if len(history) < 3:
        await message.answer(i18n.t(lang, "summary_need_more"))
        return
    await message.answer(i18n.t(lang, "summarizing"))
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    prompt = (
        f"Summarize this conversation in 5 compact bullet points:\n\n{transcript}"
        if lang == "en"
        else f"Суммаризуй этот разговор в 5 компактных пунктах:\n\n{transcript}"
    )
    try:
        reply = await asyncio.to_thread(llm.chat, cfg, [{"role": "user", "content": prompt}], [], [], lang)
    except Exception as exc:
        log.error("Summary call failed: %s", exc)
        reply = i18n.t(lang, "llm_fail")
    await message.answer(reply[: cfg.reply_limit])


@router.message(Command("model"))
async def model_cmd(message: Message, conn, cfg: Config) -> None:
    lang = user_lang(conn, message)
    args = (message.text or "").split(maxsplit=1)
    if len(args) == 1:
        installed = llm.known_models(cfg)
        listing = "\n".join(f"• {m}" for m in installed[:15]) or i18n.t(lang, "model_unreachable")
        await message.answer(
            i18n.t(lang, "model_current", model=llm.get_model(cfg), listing=listing), parse_mode="HTML"
        )
        return
    name = args[1].strip()
    installed = llm.known_models(cfg)
    if installed and not any(m == name or m.split(":")[0] == name for m in installed):
        await message.answer(i18n.t(lang, "model_missing", name=name))
        return
    llm.set_model(name)
    await message.answer(i18n.t(lang, "model_switched", name=name))


@router.message(Command("stats"))
async def stats_cmd(message: Message, conn) -> None:
    lang = user_lang(conn, message)
    s = db.stats(conn, message.chat.id)
    await message.answer(i18n.t(lang, "stats_line", **s))


@router.message(Command("forget"))
async def forget(message: Message, conn) -> None:
    db.forget(conn, message.chat.id)
    await message.answer(i18n.t(user_lang(conn, message), "forget_done"))


@router.message(Command("export"))
async def export(message: Message, conn) -> None:
    lang = user_lang(conn, message)
    data = db.export_user_data(conn, message.chat.id).encode()
    await message.answer_document(BufferedInputFile(data, filename="jarvis-data.json"), caption=i18n.t(lang, "export_sent"))


async def answer_with_llm(message: Message, conn, cfg: Config, text: str) -> None:
    lang = user_lang(conn, message, text)
    if not llm.available(cfg):
        await message.answer(i18n.t(lang, "ollama_down"))
        return

    db.save_message(conn, message.chat.id, "user", text)
    for fact in extract_facts(text):
        db.remember_fact(conn, message.chat.id, fact)

    history = db.recent(conn, message.chat.id, limit=cfg.history_depth)
    relevant = db.recall(conn, message.chat.id, text)
    known = db.facts(conn, message.chat.id)

    try:
        reply = await asyncio.to_thread(llm.chat, cfg, history, relevant, known, lang)
    except Exception as exc:
        log.error("LLM call failed: %s", exc)
        reply = i18n.t(lang, "llm_fail")

    db.save_message(conn, message.chat.id, "assistant", reply)
    await message.answer(reply[: cfg.reply_limit] or "…")


@router.message(F.photo)
async def photo(message: Message, bot: Bot, conn, cfg: Config) -> None:
    lang = user_lang(conn, message, message.caption or "")
    if not llm.available(cfg):
        await message.answer(i18n.t(lang, "ollama_down"))
        return
    caption = message.caption or "Describe this photo."
    await bot.send_chat_action(message.chat.id, "typing")
    src = await bot.get_file(message.photo[-1].file_id)
    buf = io.BytesIO()
    await bot.download_file(src.file_path, buf)
    image_b64 = base64.b64encode(buf.getvalue()).decode()
    try:
        reply = await asyncio.to_thread(
            llm.vision_chat, cfg, image_b64, caption, db.facts(conn, message.chat.id), lang
        )
    except Exception as exc:
        log.error("Vision call failed: %s", exc)
        reply = i18n.t(lang, "vision_fail")
    db.save_message(conn, message.chat.id, "user", f"[photo] {caption}")
    db.save_message(conn, message.chat.id, "assistant", reply)
    await message.answer(reply[: cfg.reply_limit])


@router.message(F.voice | F.audio_note | F.audio)
async def voice_message(message: Message, bot: Bot, conn, cfg: Config) -> None:
    lang = user_lang(conn, message)
    if not speech.available():
        await message.answer(i18n.t(lang, "voice_need_extra"))
        return
    await bot.send_chat_action(message.chat.id, "typing")
    media = message.voice or message.audio_note or message.audio
    src = await bot.get_file(media.file_id)
    buf = io.BytesIO()
    await bot.download_file(src.file_path, buf)
    try:
        text = await asyncio.to_thread(speech.transcribe, buf.getvalue(), cfg.whisper_model)
    except Exception as exc:
        log.error("STT failed: %s", exc)
        await message.answer(i18n.t(lang, "stt_fail"))
        return
    if not text:
        await message.answer(i18n.t(lang, "heard_nothing"))
        return
    await answer_with_llm(message, conn, cfg, text)


@router.message(F.text)
async def talk(message: Message, conn, cfg: Config) -> None:
    await answer_with_llm(message, conn, cfg, message.text or "")
