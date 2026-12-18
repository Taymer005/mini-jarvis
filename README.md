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
<summary><b>Только телефон (нет компьютера дома?)</b></summary>

Возьмите VPS за $4–5 у любого провайдера, пройдите Linux-гайд — готово. Jarvis
работает 24/7 в дата-центре, а вы управляете им с телефона. Всё равно дешевле
одного месяца облачного ассистента.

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
