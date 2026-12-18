import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    bot_token: str
    ollama_url: str
    model: str
    vision_model: str
    whisper_model: str
    db_path: str
    history_depth: int
    reply_limit: int


def load() -> Config:
    cfg = Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        ollama_url=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"),
        model=os.getenv("JARVIS_MODEL", "llama3.2:3b"),
        vision_model=os.getenv("JARVIS_VISION_MODEL", "llava:7b"),
        whisper_model=os.getenv("JARVIS_WHISPER_MODEL", "small"),
        db_path=os.getenv("JARVIS_DB_PATH", os.path.join(os.path.dirname(__file__), "..", "jarvis.db")),
        history_depth=int(os.getenv("JARVIS_HISTORY_DEPTH", "10")),
        reply_limit=int(os.getenv("JARVIS_REPLY_LIMIT", "4000")),
    )
    if not cfg.bot_token:
        raise SystemExit("Set the BOT_TOKEN environment variable (get one from @BotFather).")
    return cfg
