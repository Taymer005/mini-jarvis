# mini-jarvis

[![CI](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml/badge.svg)](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml)

A private AI assistant that lives on **your** machine and works from **your phone**.
Telegram bot + local LLM (Ollama) + long-term memory (SQLite). No cloud APIs, no
subscriptions, no limits — every byte stays on your hardware.

```
You (voice): "Напомни через час позвонить маме"
Jarvis:      ⏰ Will remind you in 1h 0m: позвонить маме

You (photo): [screenshot of a contract] what does clause 4 mean?
Jarvis:      Clause 4 limits liability to the fees paid in the last 12 months…

You: my name is Alex, I live in Tallinn
Jarvis: Noted, Alex.
You: where do I live?
Jarvis: You told me you live in Tallinn.
```

## Why it's different

| | Cloud assistants | mini-jarvis |
|---|---|---|
| Your messages leave your device | Always | **Never** |
| Monthly cost | $20+ | **$0** |
| Usage limits | Yes | **Unlimited** |
| Works offline | No | **Yes** (except Telegram delivery) |

## Install (one command)

```bash
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis && sh install.sh
```

Then get a token from [@BotFather](https://t.me/BotFather) and run:

```bash
BOT_TOKEN=<your-token> .venv/bin/python bot.py
```

Open Telegram on your phone — Jarvis is there.

<details>
<summary>Docker instead</summary>

```bash
BOT_TOKEN=<your-token> JARVIS_MODEL=llama3.2:3b docker compose up -d --build
```

</details>

## Features

- 🧠 **Long-term memory** — FTS5 keyword recall over your entire history + durable facts (name, city, preferences)
- 🎙 **Voice messages** — speak instead of typing (optional faster-whisper, fully local)
- 📷 **Photo understanding** — send screenshots or photos; a local vision model (llava) reads them
- ⏰ **Reminders** — `/remind 10m drink water`, delivered to your phone
- 🔀 **Model switching** — `/model` to list and swap local models on the fly
- 🔐 **You own the data** — `/export` downloads everything as JSON, `/forget` wipes it

## Requirements

- Any machine: a laptop, a mini-PC, a Raspberry Pi 5, or a $5 VPS
- [Ollama](https://ollama.com) (installed automatically by `install.sh`)
- Optional for voice: `ffmpeg` on the host

## Memory model

| Store | What | Where |
|---|---|---|
| `messages` | Full chat history (text, voice transcripts, photos) | SQLite |
| `messages_fts` | Keyword index for recall | SQLite FTS5 |
| `facts` | Durable facts | SQLite |
| `reminders` | Scheduled nudges | SQLite |

## Roadmap

- [ ] Photo recall ("show me the photo of the receipt from March")
- [ ] Email/IMAP channel
- [ ] Group-chat mode
- [ ] Proactive daily briefing

## License

MIT — see [LICENSE](LICENSE).
