# mini-jarvis

[![CI](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml/badge.svg)](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml)
[![README in English](https://img.shields.io/badge/README-in_English-blue)](README.en.md)

**Приватный ИИ-ассистент, который живёт на вашем железе и работает с вашего телефона.**
Telegram-бот + локальная LLM (Ollama) + долговременная память (SQLite). Ни облачных
API, ни подписок, ни лимитов — каждый байт остаётся на вашей технике.

```
Вы (голос): «Напомни через час позвонить маме»
Jarvis:     ⌛ Напомню через 1ч 0м: позвонить маме

Вы (фото): [скриншот договора] что значит пункт 4?
Jarvis:    Пункт 4 ограничивает ответственность суммой, уплаченной за последние 12 месяцев…

Вы: меня зовут Алексей, я живу в Таллине
Jarvis: Записал, Алексей.
Вы: а где я живу?
Jarvis: Вы говорили, что живёте в Таллине.
```

## Чем это отличается

| | Облачные ассистенты | mini-jarvis |
|---|---|---|
| Ваши сообщения уходят с устройства | Всегда | **Никогда** |
| Цена в месяц | $20+ | **$0** |
| Лимиты использования | Есть | **Без лимитов** |
| Работает офлайн | Нет | **Да** (кроме доставки в Telegram) |
| Голос + фото + память | Только в платных тарифах | **Всё включено, бесплатно** |

## Быстрый старт (2 минуты)

```bash
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
sh install.sh
BOT_TOKEN=<токен от @BotFather> .venv/bin/python bot.py
```

Открываете Telegram на телефоне — Jarvis уже там.

### Как получить токен за 60 секунд (в самом Telegram)

1. Откройте Telegram → в поиске **@BotFather** (синяя галочка) → **Start**
2. Отправьте команду `/newbot`
3. Придумайте **имя** бота — то, что видно в чате (например, `My Jarvis`)
4. Придумайте **username** — обязательно с окончанием `bot` (например, `alex_jarvis_bot`)
5. BotFather пришлёт токен вида `123456789:AAHx...` — скопируйте его
6. Подставьте в команду запуска: `BOT_TOKEN=123456789:AAHx... .venv/bin/python bot.py`

Токен — это пароль вашего бота: не публикуйте его в чатах и не коммитьте в git.

### Гайды по платформам

<details>
<summary><b>macOS</b></summary>

```bash
brew install ollama ffmpeg python@3.12
brew services start ollama
ollama pull llama3.2:3b && ollama pull llava:7b && ollama pull nomic-embed-text
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-voice.txt
BOT_TOKEN=<токен> .venv/bin/python bot.py
```

Автозапуск при входе в систему:

```bash
cp deploy/com.taymer005.jarvis.plist ~/Library/LaunchAgents/
# впишите свой токен в plist, затем:
launchctl load ~/Library/LaunchAgents/com.taymer005.jarvis.plist
```

</details>

<details>
<summary><b>Linux</b></summary>

```bash
curl -fsSL https://ollama.com/install.sh | sh
sudo apt install -y ffmpeg python3-venv
ollama pull llama3.2:3b && ollama pull llava:7b && ollama pull nomic-embed-text
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
sh install.sh
BOT_TOKEN=<токен> .venv/bin/python bot.py
```

Как сервис (стартует при загрузке):

```bash
sudo cp deploy/jarvis.service /etc/systemd/system/
# впишите свой токен в unit-файл, затем:
sudo systemctl daemon-reload && sudo systemctl enable --now jarvis
```

Идеально живёт на Raspberry Pi 5 (~8 000 ₽) — постоянный Jarvis за копейки.

</details>

<details>
<summary><b>Windows (WSL2)</b></summary>

```powershell
wsl --install -d Ubuntu
```

Дальше — гайд для Linux выше прямо в окне Ubuntu.
Пользователи Docker Desktop: просто `docker compose up -d --build` с заданным `BOT_TOKEN`.

</details>

<details>
<summary><b>Полностью бесплатно, только телефон</b></summary>

**Вариант 1 — Android: Jarvis живёт прямо в телефоне (Termux)**

Никакого компьютера и сервера — модель считается на самом телефоне:

```bash
pkg update -y && pkg install python ollama git ffmpeg
ollama serve &
ollama pull llama3.2:3b
git clone https://github.com/Taymer005/mini-jarvis && cd mini-jarvis
python -m venv .venv && .venv/bin/pip install -r requirements.txt
termux-wake-lock
BOT_TOKEN=<токен от @BotFather> .venv/bin/python bot.py
```

Советы, чтобы Android не убил Jarvis:
- выполните `termux-wake-lock` (уже в гайде выше) — не даст системе усыпить процесс
- Настройки → Приложения → Termux → Батарея → «Без ограничений»
- модель берите маленькую: `llama3.2:3b` или `qwen2.5:1.5b` на слабых телефонах

Плюс: полное владение — данные не покидают телефон вообще. Минус: телефон должен
быть включён, ответ чуть медленнее, чем на «большом» железе.

**Вариант 2 — iPhone или любой телефон из РФ: Hugging Face Spaces (бесплатно, без карты)**

Oracle из России не работает — нужна зарубежная карта. Обходной путь, где карта
не нужна вовсе и который доступен из РФ: бесплатный контейнер на Hugging Face:

1. Аккаунт на [huggingface.co](https://huggingface.co/join) — бесплатно, карта не требуется
2. **New Space** → SDK: **Docker** → Empty
3. Через веб-интерфейс (работает с телефона) загрузите файлы из репозитория:
   папку `jarvis/`, `bot.py`, `requirements.txt` и этот `Dockerfile`:

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y curl ffmpeg && curl -fsSL https://ollama.com/install.sh | sh
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY jarvis/ jarvis/
COPY bot.py ./
ENV OLLAMA_URL=http://127.0.0.1:11434
CMD ollama serve & sleep 5 && ollama pull qwen2.5:1.5b && ollama pull nomic-embed-text && python bot.py
```

4. **Settings → Variables and secrets** → Secret: `BOT_TOKEN` (токен не попадёт в код)
5. Space засыпает после 48 часов без запросов: зарегистрируйте бесплатный пинг
   на [cron-job.org](https://cron-job.org) каждые 10 минут на URL вашего Space — он не уснёт никогда

Нюансы честно: на бесплатных 2 vCPU берите маленькую модель (`qwen2.5:1.5b`),
ответы медленнее, чем на «большом» железе, а после холодного старта уходит пара
минут на загрузку модели. Зато цена — 0 ₽ и без карты.

**Вариант 3 — старый Android как домашний сервер**

Если дома пылится старый Android — это готовый бесплатный сервер: включите его в
розетку, пройдите Вариант 1 (Termux) прямо на нём, а iPhone просто открывает
Telegram. Никаких карт, дата-центров и ежемесячных платежей.

</details>

<details>
<summary><b>Docker (любая ОС)</b></summary>

```bash
BOT_TOKEN=<токен> docker compose up -d --build
```

</details>

## Возможности

- **Долговременная память** — поиск по всей истории (FTS5) + векторный поиск по смыслу (nomic-embed-text) + прочные факты
- **Инструменты** — модель сама ставит напоминания, сохраняет факты и ищет по вашей памяти (function calling)
- **Очередь сообщений** — несколько сообщений подряд склеиваются в один ответ, без каши в истории
- **Голосовые сообщения** — говорите вместо печати (faster-whisper, полностью локально)
- **Понимание фото** — скриншоты, документы, чеки; локальная vision-модель (llava) их читает
- ⌛ **Напоминания** — `/remind 10m выпить воду`, придут в Telegram
- **Саммари чата** — `/summary` сожмёт последние часы разговора в выжимку
- **Смена модели** — `/model` показывает и переключает локальные модели на лету
- **/stats** — что Jarvis помнит о вас
- **Данные принадлежат вам** — `/export` выгружает всё в JSON, `/forget` стирает
- **Всё ради телефона** — компактные ответы, индикатор «печатает», всё управление из чата

## Команды

| Команда | Что делает |
|---|---|
| *(просто пишите)* | Диалог с памятью и фактами |
| *(голосовое)* | Локально распознаётся, потом отвечается |
| *(фото + подпись)* | Анализ локальной vision-моделью |
| `/remind 1h30m позвонить маме` | Напоминание (с/м/ч/д, можно комбинировать) |
| `/reminders` | Список активных напоминаний |
| `/summary` | Саммари недавнего разговора |
| `/lang ru` · `/lang en` | Язык ответов (по умолчанию — как пишете) |
| `/model [имя]` | Показать или сменить локальную LLM |
| `/stats` | Сколько сообщений/фактов/напоминаний |
| `/export` | Скачать все ваши данные (JSON) |
| `/forget` | Стереть всё, что Jarvis о вас знает |

## Требования

- Любая машина: ноутбук, мини-ПК, Raspberry Pi 5 или VPS за $5
- [Ollama](https://ollama.com) (ставится автоматически через `install.sh`)
- Для голоса (опционально): `ffmpeg` на хосте

## Архитектура

```
bot.py                 — точка входа (5 строк)
jarvis/
  config.py            — вся конфигурация из переменных окружения
  app.py               — сборка диспетчера, воркер напоминаний
  handlers.py          — все обработчики Telegram на одном Router
  db.py                — память: SQLite + FTS5 + факты + напоминания + настройки
  llm.py               — локальные модели: чат и зрение через Ollama
  speech.py            — голосовые через faster-whisper (опционально)
  reminders.py         — парсер длительностей (включая «10м», «2ч», «1д»)
  tools.py             — инструменты для модели: напоминания, факты, поиск (function calling)
  i18n.py              — все строки на EN и RU, автоопределение языка
tests/                 — 33 теста: память, векторы, напоминания, инструменты, i18n
```

Язык ответов подстраивается автоматически: пишете по-русски — Jarvis отвечает
по-русски, по-английски — по-английски. `/lang ru` и `/lang en` переключают вручную.

Память работает на трёх уровнях: прочные факты в каждом промпте, векторный поиск
по смыслу по всей истории (легко включается/выключается: `JARVIS_VECTOR_MEMORY=0`)
и поиск по ключевым словам FTS5 как страховка. После каждого диалога модель сама извлекает
новые факты (`JARVIS_AUTO_FACTS=0` выключает). Модель может вызывать инструменты
(`JARVIS_TOOLS=0` выключает): напоминания, факты, поиск памяти.

## Модель памяти

| Хранилище | Что | Где |
|---|---|---|
| `messages` | Вся история (текст, расшифровки голоса, фото) | SQLite |
| `messages_fts` | Ключевой индекс для поиска | SQLite FTS5 |
| `facts` | Прочные факты | SQLite |
| `reminders` | Напоминания | SQLite |

## Роадмап

- [ ] Воспоминания по фото («покажи чек из марта»)
- [ ] Канал Email/IMAP
- [ ] Режим групповых чатов
- [ ] Проактивный утренний брифинг

## Поддержать проект

mini-jarvis бесплатен и останется бесплатным. Если он сэкономил вам деньги на
подписках — можно поддержать разработку донатом в TON:

**TON:** `UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx`

Отсканируйте QR или просто **нажмите на него с телефона** — откроется Tonkeeper:

<p align="center">
  <a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">
    <img src="docs/donate-qr.png" alt="Задонатить через Tonkeeper" width="220">
  </a>
</p>

<p align="center"><a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">→ Открыть в Tonkeeper</a> · <a href="ton://transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">ton:// ссылка</a></p>

---

# mini-jarvis (English)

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

### Get the token in 60 seconds (inside Telegram)

1. Open Telegram → search **@BotFather** (blue check) → **Start**
2. Send `/newbot`
3. Choose a display **name** (e.g. `My Jarvis`)
4. Choose a **username** — it must end with `bot` (e.g. `alex_jarvis_bot`)
5. BotFather replies with a token like `123456789:AAHx...` — copy it
6. Plug it into the run command: `BOT_TOKEN=123456789:AAHx... .venv/bin/python bot.py`

The token is your bot's password: never post it publicly or commit it to git.

### Platform guides

<details>
<summary><b>macOS</b></summary>

```bash
brew install ollama ffmpeg python@3.12
brew services start ollama
ollama pull llama3.2:3b && ollama pull llava:7b && ollama pull nomic-embed-text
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
ollama pull llama3.2:3b && ollama pull llava:7b && ollama pull nomic-embed-text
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
<summary><b>Fully free, phone-only</b></summary>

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
CMD ollama serve & sleep 5 && ollama pull qwen2.5:1.5b && ollama pull nomic-embed-text && python bot.py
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

- **Long-term memory** — FTS5 keyword recall + semantic vector search (nomic-embed-text) over your entire history + durable facts
- **Tools** — the model itself sets reminders, saves facts and searches your memory (function calling)
- **Message queue** — several messages in a row merge into one answer, no history soup
- **Voice messages** — speak instead of typing (faster-whisper, fully local)
- **Photo understanding** — screenshots, documents, receipts; a local vision model (llava) reads them
- ⌛ **Reminders** — `/remind 10m drink water`, delivered to your phone
- **Chat summaries** — `/summary` condenses the last hours of conversation
- **Model switching** — `/model` lists and swaps local models on the fly
- **/stats** — what Jarvis remembers about you
- **You own the data** — `/export` downloads everything as JSON, `/forget` wipes it
- **Phone-first** — compact replies, typing indicators, everything controlled from the chat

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
  tools.py             — model tools: reminders, facts, memory search (function calling)
  i18n.py              — every string in EN and RU, automatic language detection
tests/                 — 33 tests: db, vectors, reminders, tools, i18n
```

The reply language adapts automatically: write in Russian — Jarvis answers in
Russian; write in English — it answers in English. `/lang ru` and `/lang en`
switch it manually.

Memory works on three levels: durable facts in every prompt, semantic vector
search over the whole history (toggle with `JARVIS_VECTOR_MEMORY=0`), and FTS5
keyword search as a fallback. After every dialogue the model extracts new facts
by itself (`JARVIS_AUTO_FACTS=0` disables). The model can call tools
(`JARVIS_TOOLS=0` disables): reminders, facts, memory search.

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

## Support the project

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


