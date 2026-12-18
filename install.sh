#!/usr/bin/env sh
set -eu

echo "== mini-jarvis installer =="

if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 is required: https://python.org"; exit 1
fi

if ! command -v ollama >/dev/null 2>&1; then
    echo "Installing Ollama…"
    curl -fsSL https://ollama.com/install.sh | sh
fi

echo "Pulling local models (this happens once)…"
ollama pull llama3.2:3b >/dev/null
ollama pull llava:7b >/dev/null
ollama pull nomic-embed-text >/dev/null

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt -r requirements-voice.txt

echo
echo "== Done =="
echo "1. Get a bot token from @BotFather on Telegram"
echo "2. Run:  BOT_TOKEN=<your-token> .venv/bin/python bot.py"
