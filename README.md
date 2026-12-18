# mini-jarvis

[![CI](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml/badge.svg)](https://github.com/Taymer005/mini-jarvis/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![README in English](https://img.shields.io/badge/README-in_English-blue)](README.en.md)

**Приватный ИИ-ассистент, который живёт на вашем железе и работает с вашего телефона.**
Telegram-бот + локальная LLM (Ollama) + долговременная память (SQLite). Ни облачных
API, ни подписок, ни лимитов — каждый байт остаётся на вашей технике.

```
Вы (голос): «Напомни через час позвонить маме»
Jarvis:     ⏰ Напомню через 1ч 0м: позвонить маме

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

### Гайды по платформам

<details>
<summary><b>macOS</b></summary>

```bash
brew install ollama ffmpeg python@3.12
brew services start ollama
ollama pull llama3.2:3b && ollama pull llava:7b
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
ollama pull llama3.2:3b && ollama pull llava:7b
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
<summary><b>💸 Полностью бесплатно, только телефон</b></summary>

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

**Вариант 2 — iPhone или любой телефон: бесплатный сервер 24/7 (Oracle Cloud Free Tier)**

Oracle раздаёт VPS бесплатно навсегда (ARM до 4 ядер и 24 ГБ ОЗУ в Always Free):

1. Зарегистрируйтесь на [oracle.com/cloud/free](https://www.oracle.com/cloud/free/) — карта нужна только для проверки, не списывается
2. Создайте инстанс **VM.Standard.A1.Flex** (Ubuntu, 2–4 OCPU, 12–24 ГБ) — в бесплатном лимите
3. Поставьте на телефон бесплатный SSH-клиент — [Termius](https://termius.com/)
4. Подключитесь по публичному IP инстанса и пройдите **Linux-гайд выше** (5 команд)

Итог: Jarvis работает 24/7 в облаке, телефон просто открывает Telegram. Вы платите **0 ₽**.

</details>

<details>
<summary><b>Docker (любая ОС)</b></summary>

```bash
BOT_TOKEN=<токен> docker compose up -d --build
```

</details>

## Возможности

- 🧠 **Долговременная память** — поиск по всей истории (FTS5) + прочные факты (имя, город, предпочтения)
- 🎙 **Голосовые сообщения** — говорите вместо печати (faster-whisper, полностью локально)
- 📷 **Понимание фото** — скриншоты, документы, чеки; локальная vision-модель (llava) их читает
- ⏰ **Напоминания** — `/remind 10m выпить воду`, придут в Telegram
- 📝 **Саммари чата** — `/summary` сожмёт последние часы разговора в выжимку
- 🔀 **Смена модели** — `/model` показывает и переключает локальные модели на лету
- 📊 **/stats** — что Jarvis помнит о вас
- 🔐 **Данные принадлежат вам** — `/export` выгружает всё в JSON, `/forget` стирает
- 📱 **Всё ради телефона** — компактные ответы, индикатор «печатает», всё управление из чата

## Команды

| Команда | Что делает |
|---|---|
| *(просто пишите)* | Диалог с памятью и фактами |
| *(голосовое)* | Локально распознаётся, потом отвечается |
| *(фото + подпись)* | Анализ локальной vision-моделью |
| `/remind 1h30m позвонить маме` | Напоминание (с/м/ч/д, можно комбинировать) |
| `/reminders` | Список активных напоминаний |
| `/summary` | Саммари недавнего разговора |
| `/model [имя]` | Показать или сменить локальную LLM |
| `/stats` | Сколько сообщений/фактов/напоминаний |
| `/export` | Скачать все ваши данные (JSON) |
| `/forget` | Стереть всё, что Jarvis о вас знает |

## Требования

- Любая машина: ноутбук, мини-ПК, Raspberry Pi 5 или VPS за $5
- [Ollama](https://ollama.com) (ставится автоматически через `install.sh`)
- Для голоса (опционально): `ffmpeg` на хосте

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

## Поддержать проект 💛

mini-jarvis бесплатен и останется бесплатным. Если он сэкономил вам деньги на
подписках — можно поддержать разработку донатом в TON:

**TON:** `UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx`

Отсканируйте QR или просто **нажмите на него с телефона** — откроется Tonkeeper:

<p align="center">
  <a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">
    <img src="docs/donate-qr.png" alt="Задонатить через Tonkeeper" width="220">
  </a>
</p>

<p align="center"><a href="https://app.tonkeeper.com/transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">📲 Открыть в Tonkeeper</a> · <a href="ton://transfer/UQCS0hP75N7YMTd91tXhPATDMObzFqx0Dz-TBLAEi0iC4KSx">ton:// ссылка</a></p>

## Лицензия

MIT — см. [LICENSE](LICENSE).
