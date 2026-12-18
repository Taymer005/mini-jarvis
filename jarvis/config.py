import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    bot_token: str
    ollama_url: str
    model: str
    vision_model: str
    whisper_model: str
    embed_model: str
    db_path: str
    history_depth: int
    reply_limit: int
    temperature: float
    num_ctx: int
    tools_enabled: bool
    auto_facts: bool
    vector_memory: bool
    debounce_seconds: float
    keep_alive: str


def _env_bool(name: str, default: str = "1") -> bool:
    return os.getenv(name, default).lower() not in ("0", "false", "no")


def load() -> Config:
    cfg = Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        ollama_url=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"),
        model=os.getenv("JARVIS_MODEL", "llama3.2:3b"),
        vision_model=os.getenv("JARVIS_VISION_MODEL", "llava:7b"),
        whisper_model=os.getenv("JARVIS_WHISPER_MODEL", "small"),
        embed_model=os.getenv("JARVIS_EMBED_MODEL", "nomic-embed-text"),
        db_path=os.getenv("JARVIS_DB_PATH", os.path.join(os.path.dirname(__file__), "..", "jarvis.db")),
        history_depth=int(os.getenv("JARVIS_HISTORY_DEPTH", "10")),
        reply_limit=int(os.getenv("JARVIS_REPLY_LIMIT", "4000")),
        temperature=float(os.getenv("JARVIS_TEMPERATURE", "0.4")),
        num_ctx=int(os.getenv("JARVIS_NUM_CTX", "8192")),
        tools_enabled=_env_bool("JARVIS_TOOLS"),
        auto_facts=_env_bool("JARVIS_AUTO_FACTS"),
        vector_memory=_env_bool("JARVIS_VECTOR_MEMORY"),
        debounce_seconds=float(os.getenv("JARVIS_DEBOUNCE", "2.5")),
        keep_alive=os.getenv("JARVIS_KEEP_ALIVE", "30m"),
    )
    if not cfg.bot_token:
        raise SystemExit("Set the BOT_TOKEN environment variable (get one from @BotFather).")
    return cfg
