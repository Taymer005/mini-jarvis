"""Local LLM backend via the Ollama HTTP API."""

import httpx

from .config import Config

SYSTEM_PROMPTS = {
    "en": (
        "You are Jarvis, a private assistant running fully on the user's own machine. "
        "Nothing leaves it. Be concise, direct and helpful. Reply in English. "
        "The FACTS and RELEVANT MEMORY sections contain what you remember about this user; "
        "use them naturally and never invent memories."
    ),
    "ru": (
        "Ты Джарвис, приватный ассистент, работающий полностью на машине пользователя. "
        "Ничего не покидает её. Отвечай кратко, по делу и дружелюбно. Отвечай по-русски. "
        "Разделы ФАКТЫ и РЕЛЕВАНТНАЯ ПАМЯТЬ содержат то, что ты помнишь об этом пользователе; "
        "используй их естественно и никогда не выдумывай воспоминания."
    ),
}

_current_model: str | None = None


def bind_model(cfg: Config) -> None:
    global _current_model
    _current_model = cfg.model


def get_model(cfg: Config) -> str:
    return _current_model or cfg.model


def set_model(name: str) -> None:
    global _current_model
    _current_model = name


def available(cfg: Config, timeout: float = 3.0) -> bool:
    try:
        httpx.get(f"{cfg.ollama_url}/api/tags", timeout=timeout)
        return True
    except httpx.HTTPError:
        return False


def known_models(cfg: Config) -> list[str]:
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(f"{cfg.ollama_url}/api/tags")
            resp.raise_for_status()
            return [m["name"] for m in resp.json().get("models", [])]
    except httpx.HTTPError:
        return []


def _context(memory: list[str], known_facts: list[str]) -> str:
    parts = []
    if known_facts:
        parts.append("FACTS / ФАКТЫ:\n" + "\n".join(f"- {f}" for f in known_facts))
    if memory:
        parts.append("RELEVANT MEMORY / РЕЛЕВАНТНАЯ ПАМЯТЬ:\n" + "\n".join(f"- {m}" for m in memory))
    return "\n".join(parts)


def chat(cfg: Config, history: list[dict], memory: list[str], known_facts: list[str], lang: str = "en") -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPTS.get(lang, SYSTEM_PROMPTS["en"])}]
    context = _context(memory, known_facts)
    if context:
        messages.append({"role": "system", "content": context})
    messages.extend(history)

    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            f"{cfg.ollama_url}/api/chat",
            json={"model": get_model(cfg), "messages": messages, "stream": False},
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]


def vision_chat(cfg: Config, image_b64: str, caption: str, known_facts: list[str], lang: str = "en") -> str:
    prompt = ""
    if known_facts:
        prompt += "FACTS / ФАКТЫ: " + "; ".join(known_facts) + "\n"
    prompt += f"The user sent a photo with the caption: {caption}"
    with httpx.Client(timeout=180.0) as client:
        resp = client.post(
            f"{cfg.ollama_url}/api/chat",
            json={
                "model": cfg.vision_model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPTS.get(lang, SYSTEM_PROMPTS["en"])},
                    {"role": "user", "content": prompt, "images": [image_b64]},
                ],
                "stream": False,
            },
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
