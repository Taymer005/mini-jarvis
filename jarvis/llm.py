"""Local LLM backend via the Ollama HTTP API: chat, vision, embeddings, tools."""

import json

import httpx

from .config import Config

SYSTEM_PROMPTS = {
    "en": (
        "You are Jarvis, a private assistant running fully on the user's own machine. "
        "Nothing leaves it. Be concise, direct and helpful — this is a chat, keep answers short. "
        "Reply in English. Use FACTS and RELEVANT MEMORY when relevant and never invent memories. "
        "If you do not know something, say so. You may call the provided tools to set reminders, "
        "save facts about the user or search their memory when the request needs it."
    ),
    "ru": (
        "Ты Джарвис, приватный ассистент, работающий полностью на машине пользователя. "
        "Ничего не покидает её. Отвечай кратко, по делу и дружелюбно — это чат. "
        "Отвечай по-русски. Используй ФАКТЫ и РЕЛЕВАНТНУЮ ПАМЯТЬ, когда уместно, и никогда "
        "не выдумывай воспоминания. Если не знаешь — скажи прямо. Ты можешь вызывать доступные "
        "инструменты, чтобы ставить напоминания, сохранять факты о пользователе и искать по его памяти."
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


def _options(cfg: Config) -> dict:
    return {"temperature": cfg.temperature, "num_ctx": cfg.num_ctx}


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


def warmup(cfg: Config) -> bool:
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(
                f"{cfg.ollama_url}/api/generate",
                json={
                    "model": get_model(cfg),
                    "prompt": "",
                    "stream": False,
                    "keep_alive": cfg.keep_alive,
                    "options": {"num_predict": 1},
                },
            )
            return resp.status_code == 200
    except httpx.HTTPError:
        return False


def embed(cfg: Config, text: str) -> list[float] | None:
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                f"{cfg.ollama_url}/api/embeddings",
                json={"model": cfg.embed_model, "prompt": text},
            )
            resp.raise_for_status()
            return resp.json().get("embedding")
    except httpx.HTTPError:
        return None


def _context(memory: list[str], known_facts: list[str]) -> str:
    parts = []
    if known_facts:
        parts.append("FACTS / ФАКТЫ:\n" + "\n".join(f"- {f}" for f in known_facts))
    if memory:
        parts.append("RELEVANT MEMORY / РЕЛЕВАНТНАЯ ПАМЯТЬ:\n" + "\n".join(f"- {m}" for m in memory))
    return "\n".join(parts)


def base_messages(cfg: Config, history: list[dict], memory: list[str], known_facts: list[str], lang: str) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM_PROMPTS.get(lang, SYSTEM_PROMPTS["en"])}]
    context = _context(memory, known_facts)
    if context:
        messages.append({"role": "system", "content": context})
    messages.extend(history)
    return messages


def chat(cfg: Config, history: list[dict], memory: list[str], known_facts: list[str], lang: str = "en") -> str:
    messages = base_messages(cfg, history, memory, known_facts, lang)
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            f"{cfg.ollama_url}/api/chat",
            json={
                "model": get_model(cfg),
                "messages": messages,
                "stream": False,
                "keep_alive": cfg.keep_alive,
                "options": _options(cfg),
            },
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]


def chat_with_tools(
    cfg: Config,
    messages: list[dict],
    tools: list[dict],
    executor,
) -> tuple[str, list[str]]:
    """Run a tool-calling loop. executor(name, args) -> any. Returns (reply, calls_made)."""
    calls_made: list[str] = []
    payload = {
        "model": get_model(cfg),
        "messages": messages,
        "tools": tools,
        "stream": False,
        "keep_alive": cfg.keep_alive,
        "options": _options(cfg),
    }
    with httpx.Client(timeout=180.0) as client:
        for _ in range(3):
            resp = client.post(f"{cfg.ollama_url}/api/chat", json=payload)
            resp.raise_for_status()
            msg = resp.json()["message"]
            payload["messages"].append(msg)
            tool_calls = msg.get("tool_calls") or []
            if not tool_calls:
                return msg.get("content", ""), calls_made
            for call in tool_calls:
                fn = call.get("function", {})
                name = fn.get("name", "")
                args = fn.get("arguments") or {}
                calls_made.append(name)
                try:
                    result = executor(name, args)
                except Exception as exc:
                    result = {"error": str(exc)}
                payload["messages"].append(
                    {"role": "tool", "name": name, "content": json.dumps(result, ensure_ascii=False)}
                )
    return payload["messages"][-1].get("content", ""), calls_made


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
                "keep_alive": cfg.keep_alive,
                "options": {"num_ctx": cfg.num_ctx},
            },
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]


def extract_facts_llm(cfg: Config, user_text: str, assistant_text: str, existing: list[str]) -> list[str]:
    prompt = (
        "Extract durable facts about the user from this exchange (name, place, work, "
        "preferences, plans, constraints). Reply ONLY with a JSON array of short fact "
        "strings, no commentary. Do not repeat known facts. If nothing new, reply [].\n\n"
        f"Known facts: {json.dumps(existing, ensure_ascii=False)}\n\n"
        f"User: {user_text}\nAssistant: {assistant_text}"
    )
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            f"{cfg.ollama_url}/api/chat",
            json={
                "model": get_model(cfg),
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "format": "json",
                "keep_alive": cfg.keep_alive,
                "options": {"temperature": 0.0, "num_ctx": cfg.num_ctx},
            },
        )
        resp.raise_for_status()
        raw = resp.json()["message"]["content"].strip()
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if isinstance(parsed, dict):
        parsed = parsed.get("facts", [])
    if not isinstance(parsed, list):
        return []
    return [str(f).strip() for f in parsed if str(f).strip()][:5]
