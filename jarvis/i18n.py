import re

CYRILLIC_RE = re.compile(r"[а-яё]", re.IGNORECASE)

STRINGS = {
    "en": {
        "greeting": (
            "⚙ <b>Jarvis — your private assistant. Everything stays on this machine.</b>\n\n"
            "Just talk to me, send voice messages or photos.\n\n"
            "<b>Commands</b>\n"
            "/remind 10m drink water — set a reminder (s/m/h/d)\n"
            "/reminders — list pending reminders\n"
            "/summary — summarize recent conversation\n"
            "/model — show or switch the local model\n"
            "/lang — switch my language\n"
            "/stats — what I remember about you\n"
            "/export — download your data as JSON\n"
            "/forget — wipe my memory of you"
        ),
        "ollama_down": "✗ Ollama is not reachable. Start it first: `ollama serve`",
        "forget_done": "✔ Done. I remember nothing about you.",
        "export_sent": "▤ Your data, as promised.",
        "stats_line": "▤ Messages: {messages} · Facts: {facts} · Pending reminders: {reminders}",
        "remind_usage": "⌨ Usage: /remind 10m drink water (units: s, m, h, d)",
        "remind_set": "⌛ Will remind you in {when}: {text}",
        "reminders_empty": "⌛ No pending reminders.",
        "reminders_line": "• {text} — in {when}",
        "reminder_push": "⌛ Reminder: {text}",
        "summary_need_more": "✎ Not enough conversation yet to summarize.",
        "summarizing": "✎ Summarizing…",
        "llm_fail": "⚠ The local model failed. Is Ollama running with the right model pulled?",
        "voice_need_extra": (
            "♪ Voice needs the optional speech extra:\n"
            "pip install -r requirements-voice.txt\n(and ffmpeg installed on the machine)"
        ),
        "stt_fail": "✗ Could not transcribe that. Is ffmpeg installed?",
        "heard_nothing": "✎ I heard nothing.",
        "vision_fail": "✗ Could not analyse the photo. Is the vision model pulled? Try: ollama pull llava:7b",
        "model_current": "⚙ Current model: <b>{model}</b>\n\nInstalled:\n{listing}",
        "model_missing": "✗ Model {name} is not pulled. Run: ollama pull {name}",
        "model_switched": "✔ Switched to {name}.",
        "model_unreachable": "✗ (Ollama unreachable)",
        "lang_set": "✔ Language set to English.",
    },
    "ru": {
        "greeting": (
            "⚙ <b>Jarvis — ваш приватный ассистент. Всё остаётся на этой машине.</b>\n\n"
            "Просто пишите мне, шлите голосовые и фото.\n\n"
            "<b>Команды</b>\n"
            "/remind 10m выпить воду — напоминание (с/м/ч/д)\n"
            "/reminders — список напоминаний\n"
            "/summary — саммари недавнего разговора\n"
            "/model — показать или сменить модель\n"
            "/lang — сменить мой язык\n"
            "/stats — что я помню о вас\n"
            "/export — скачать ваши данные в JSON\n"
            "/forget — стереть память о вас"
        ),
        "ollama_down": "✗ Ollama недоступен. Запустите: `ollama serve`",
        "forget_done": "✔ Готово. Я ничего о вас не помню.",
        "export_sent": "▤ Ваши данные, как обещал.",
        "stats_line": "▤ Сообщений: {messages} · Фактов: {facts} · Напоминаний: {reminders}",
        "remind_usage": "⌨ Использование: /remind 10m выпить воду (единицы: с, м, ч, д)",
        "remind_set": "⌛ Напомню через {when}: {text}",
        "reminders_empty": "⌛ Напоминаний нет.",
        "reminders_line": "• {text} — через {when}",
        "reminder_push": "⌛ Напоминание: {text}",
        "summary_need_more": "✎ Разговора пока мало для саммари.",
        "summarizing": "✎ Суммирую…",
        "llm_fail": "⚠ Локальная модель не ответила. Ollama запущена и модель скачана?",
        "voice_need_extra": (
            "♪ Для голоса нужен опциональный пакет:\n"
            "pip install -r requirements-voice.txt\n(и ffmpeg на машине)"
        ),
        "stt_fail": "✗ Не удалось распознать. ffmpeg установлен?",
        "heard_nothing": "✎ Я ничего не расслышал.",
        "vision_fail": "✗ Не удалось разобрать фото. Vision-модель скачана? Попробуйте: ollama pull llava:7b",
        "model_current": "⚙ Текущая модель: <b>{model}</b>\n\nУстановлены:\n{listing}",
        "model_missing": "✗ Модель {name} не скачана. Выполните: ollama pull {name}",
        "model_switched": "✔ Переключился на {name}.",
        "model_unreachable": "✗ (Ollama недоступна)",
        "lang_set": "✔ Язык переключён на русский.",
    },
}


def detect_lang(text: str) -> str:
    return "ru" if CYRILLIC_RE.search(text) else "en"


def t(lang: str, key: str, **kwargs) -> str:
    template = STRINGS.get(lang, STRINGS["en"]).get(key) or STRINGS["en"].get(key, key)
    return template.format(**kwargs) if kwargs else template
