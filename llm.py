"""Local LLM backend via the Ollama HTTP API."""

import os

import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("JARVIS_MODEL", "llama3.2:3b")

SYSTEM_PROMPT = (
    "You are Jarvis, a private assistant running fully on the user's own machine. "
    "Nothing leaves it. Be concise, direct and helpful. "
    "The FACTS and RELEVANT MEMORY sections contain what you remember about this user; "
    "use them naturally and never invent memories."
)


def available(timeout: float = 3.0) -> bool:
    try:
        httpx.get(f"{OLLAMA_URL}/api/tags", timeout=timeout)
        return True
    except httpx.HTTPError:
        return False


def chat(history: list[dict], memory: list[str], known_facts: list[str]) -> str:
    context = ""
    if known_facts:
        context += "FACTS about the user:\n" + "\n".join(f"- {f}" for f in known_facts) + "\n"
    if memory:
        context += "RELEVANT MEMORY:\n" + "\n".join(f"- {m}" for m in memory)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if context.strip():
        messages.append({"role": "system", "content": context})
    messages.extend(history)

    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": MODEL, "messages": messages, "stream": False},
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
