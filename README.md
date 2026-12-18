# mini-jarvis

A private AI assistant in one command. Telegram bot + local LLM (Ollama) + long-term
memory (SQLite). No cloud APIs, no subscriptions, no limits — every byte stays on your
machine.

```
You: my name is Alex, I live in Tallinn
Jarvis: Noted, Alex. What can I do for you?
You: where do I live?
Jarvis: You told me you live in Tallinn.
```

## Install (3 commands)

```bash
curl -fsSL https://ollama.com/install.sh | sh && ollama pull llama3.2:3b
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
BOT_TOKEN=<token from @BotFather> .venv/bin/python bot.py
```

## Features

- **Private by design** — the LLM runs locally via [Ollama](https://ollama.com); no data ever leaves the machine
- **Long-term memory** — FTS5 keyword recall over your whole chat history, plus explicit facts it remembers forever
- **Zero recurring cost** — no paid models, no quotas; runs on a laptop or a Raspberry Pi 5
- **You own the data** — `/export` dumps everything it knows about you, `/forget` wipes it

## Memory model

| Store | What | Where |
|---|---|---|
| `messages` | Full chat history | SQLite |
| `messages_fts` | Keyword index for recall | SQLite FTS5 |
| `facts` | Durable facts (name, city, preferences) | SQLite |

## Roadmap

- [ ] Voice messages (local Whisper)
- [ ] Email/IMAP channel
- [ ] Photo recall (CLIP embeddings)
- [ ] Scheduled pro-active reminders

## License

MIT — see [LICENSE](LICENSE).
