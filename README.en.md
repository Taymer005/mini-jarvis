# mini-jarvis

[![CI](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml/badge.svg)](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml)
[![README на русском](https://img.shields.io/badge/README-%D0%BD%D0%B0%20%D1%80%D1%83%D1%81%D1%81%D0%BA%D0%BE%D0%BC-blue)](README.md)

**A private AI assistant that lives on your machine and works from your phone.**
Telegram bot + local LLM (Ollama) + long-term memory (SQLite). No cloud APIs, no
subscriptions, no limits — every byte stays on your hardware.

```
You (voice): "Remind me in an hour to call mom"
Jarvis:      ⌛ Will remind you in 1h 0m: call mom

You (photo): [contract screenshot] what does clause 4 mean?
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
| Voice + photos + memory | Paid tiers only | **Included, free** |

## Quick start (2 minutes)

```bash
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
sh install.sh
BOT_TOKEN=<token from @BotFather> .venv/bin/python bot.py
```

Open Telegram on your phone — Jarvis is already there.

### Platform guides

<details>
<summary><b>macOS</b></summary>

```bash
brew install ollama ffmpeg python@3.12
brew services start ollama
ollama pull llama3.2:3b && ollama pull llava:7b
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-voice.txt
BOT_TOKEN=<token> .venv/bin/python bot.py
```

Run at login (background daemon):

```bash
cp deploy/com.taymer005.jarvis.plist ~/Library/LaunchAgents/
# put your token inside the plist, then:
launchctl load ~/Library/LaunchAgents/com.taymer005.jarvis.plist
```

</details>

<details>
<summary><b>Linux</b></summary>

```bash
curl -fsSL https://ollama.com/install.sh | sh
sudo apt install -y ffmpeg python3-venv
ollama pull llama3.2:3b && ollama pull llava:7b
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
sh install.sh
BOT_TOKEN=<token> .venv/bin/python bot.py
```

Run as a service (starts on boot):

```bash
sudo cp deploy/jarvis.service /etc/systemd/system/
# put your token inside the unit file, then:
sudo systemctl daemon-reload && sudo systemctl enable --now jarvis
```

Works great on a Raspberry Pi 5 ($80) — the perfect always-on Jarvis box.

</details>

<details>
<summary><b>Windows (WSL2)</b></summary>

```powershell
wsl --install -d Ubuntu
```

Then follow the Linux guide above inside the Ubuntu window.
Docker Desktop users: just `docker compose up -d --build` with `BOT_TOKEN` set.

</details>

<details>
<summary><b>★ Fully free, phone-only</b></summary>

**Option 1 — Android: Jarvis lives right on your phone (Termux)**

No computer, no server — the model runs on the phone itself:

```bash
pkg update -y && pkg install python ollama git ffmpeg
ollama serve &
ollama pull llama3.2:3b
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
python -m venv .venv && .venv/bin/pip install -r requirements.txt
termux-wake-lock
BOT_TOKEN=<token from @BotFather> .venv/bin/python bot.py
```

Tips so Android doesn't kill Jarvis:
- run `termux-wake-lock` (already in the guide) — keeps the process awake
- Settings → Apps → Termux → Battery → "Unrestricted"
- stick to small models: `llama3.2:3b`, or `qwen2.5:1.5b` on weaker phones

Pro: total ownership — data never leaves the phone. Con: the phone must stay on,
replies are a bit slower than on dedicated hardware.

**Option 2 — iPhone or any phone: free 24/7 server (Oracle Cloud Free Tier)**

Oracle gives away a VPS free forever (up to 4 ARM cores and 24 GB RAM in Always Free):

1. Sign up at [oracle.com/cloud/free](https://www.oracle.com/cloud/free/) — a card is required only for verification, never charged
2. Create a **VM.Standard.A1.Flex** instance (Ubuntu, 2–4 OCPU, 12–24 GB) — within the free tier
3. Install a free SSH client on your phone — [Termius](https://termius.com/)
4. Connect via the instance's public IP and follow the **Linux guide above** (5 commands)

Result: Jarvis runs 24/7 in the cloud, your phone just opens Telegram. You pay **$0**.

**Option 3 — no card at all: Hugging Face Spaces (also works in Russia)**

If you can't use a foreign card (e.g. you're in Russia), run Jarvis in a free
Hugging Face Space — no card required, no monthly limits:

1. Account at [huggingface.co](https://huggingface.co/join) — free, no card
2. **New Space** → SDK: **Docker** → Empty
3. Upload via the web UI (works from a phone): the `jarvis/` folder, `bot.py`, `requirements.txt` and this `Dockerfile`:

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y curl ffmpeg && curl -fsSL https://ollama.com/install.sh | sh
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY jarvis/ jarvis/
COPY bot.py ./
ENV OLLAMA_URL=http://127.0.0.1:11434
CMD ollama serve & sleep 5 && ollama pull qwen2.5:1.5b && python bot.py
```

4. **Settings → Variables and secrets** → Secret: `BOT_TOKEN` (the token never enters the code)
5. Spaces sleep after 48 idle hours: set a free ping on [cron-job.org](https://cron-job.org)
   every 10 minutes to your Space URL — it will never sleep

Honest caveats: on the free 2 vCPU stick to a small model (`qwen2.5:1.5b`),
replies are slower, and a cold start takes a couple of minutes to load the model.
The price is still $0 with no card.

**Option 4 — an old Android as a home server**

An old Android lying around the house is a ready-made free server: plug it in,
run Option 1 (Termux) on it, and your iPhone just opens Telegram. No cards, no
datacenters, no monthly bills.

</details>

<details>
<summary><b>Docker (any OS)</b></summary>

```bash
BOT_TOKEN=<token> docker compose up -d --build
```

</details>

## Features

- ✦ **Long-term memory** — FTS5 keyword recall over your entire history + durable facts (name, city, preferences)
- ♪ **Voice messages** — speak instead of typing (faster-whisper, fully local)
- ▣ **Photo understanding** — screenshots, documents, receipts; a local vision model (llava) reads them
- ⌛ **Reminders** — `/remind 10m drink water`, delivered to your phone
- ✎ **Chat summaries** — `/summary` condenses the last hours of conversation
- ⇄ **Model switching** — `/model` lists and swaps local models on the fly
- ▤ **/stats** — what Jarvis remembers about you
- ✓ **You own the data** — `/export` downloads everything as JSON, `/forget` wipes it
- ⌨ **Phone-first** — compact replies, typing indicators, everything controlled from the chat

## Commands

| Command | What it does |
|---|---|
| *(just talk)* | Chat with memory and facts |
| *(voice message)* | Transcribed locally, then answered |
| *(photo + caption)* | Analysed by the local vision model |
| `/remind 1h30m call mom` | Set a reminder (s/m/h/d, combinable) |
| `/reminders` | List pending reminders |
| `/summary` | Summarize recent conversation |
| `/lang ru` · `/lang en` | Reply language (defaults to yours) |
| `/model [name]` | Show or switch the local LLM |
| `/stats` | Message/fact/reminder counts |
| `/export` | Download all your data (JSON) |
| `/forget` | Wipe everything Jarvis knows about you |

## Requirements

- Any machine: laptop, mini-PC, Raspberry Pi 5, or a $5 VPS
- [Ollama](https://ollama.com) (installed automatically by `install.sh`)
- Optional for voice: `ffmpeg` on the host

## Architecture

```
bot.py                 — entry point (5 lines)
jarvis/
  config.py            — all configuration from environment variables
  app.py               — dispatcher wiring, reminder worker
  handlers.py          — every Telegram handler on a single Router
  db.py                — memory: SQLite + FTS5 + facts + reminders + settings
  llm.py               — local models: chat and vision via Ollama
  speech.py            — voice via faster-whisper (optional)
  reminders.py         — duration parser (including "10m", "2h", "1d")
  i18n.py              — every string in EN and RU, automatic language detection
tests/                 — 21 tests: db, reminders, i18n
```

The reply language adapts automatically: write in Russian — Jarvis answers in
Russian; write in English — it answers in English. `/lang ru` and `/lang en`
switch it manually.

## Memory model

| Store | What | Where |
|---|---|---|
| `messages` | Full history (text, voice transcripts, photos) | SQLite |
| `messages_fts` | Keyword index for recall | SQLite FTS5 |
| `facts` | Durable facts | SQLite |
| `reminders` | Scheduled nudges | SQLite |

## Roadmap

- [ ] Photo recall ("show me the receipt from March")
- [ ] Email/IMAP channel
- [ ] Group-chat mode
- [ ] Proactive daily briefing

## Support the project ★

mini-jarvis is free and will stay free. If it saved you money on subscriptions,
consider a TON donation — it keeps development alive:

**TON:** `UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx`

Scan the QR or just **tap it on your phone** — it opens Tonkeeper:

<p align="center">
  <a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">
    <img src="docs/donate-qr.png" alt="Donate via Tonkeeper" width="220">
  </a>
</p>

<p align="center"><a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">→ Open in Tonkeeper</a> · <a href="ton://transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">ton:// link</a></p>

