# Промо-комплект mini-jarvis

Готовые тексты для публикации. Всё честно: никаких выдуманных цифр — замените
плейсхолдеры реальными результатами, когда появятся.

## Одно предложение (EN)

> mini-jarvis — a private AI assistant that runs entirely on your own hardware:
> Telegram bot + local LLM (Ollama) + long-term memory. Voice, photos, reminders.
> No cloud, no subscriptions, no limits.

## Одно предложение (RU)

> mini-jarvis — приватный ИИ-ассистент, который работает целиком на вашем железе:
> Telegram-бот + локальная LLM (Ollama) + долговременная память. Голос, фото,
> напоминания. Без облака, подписок и лимитов.

## Reddit — r/selfhosted, r/LocalLLaMA (EN)

**Title:** I built an open-source private AI assistant that runs on a Raspberry Pi — Telegram bot with long-term memory, voice and photo understanding, zero cloud

**Body:**

> Tired of $20/month assistants that ship your messages to someone else's cloud,
> I built mini-jarvis: a Telegram bot where the LLM runs locally via Ollama and
> the memory is a plain SQLite file on your disk.
>
> What it does:
> - Remembers facts about you across sessions (FTS5 recall + durable facts)
> - Voice messages, transcribed locally (faster-whisper)
> - Reads photos and screenshots with a local vision model (llava)
> - Reminders delivered to your phone
> - /export gives you every byte it knows about you as JSON, /forget wipes it
>
> One-command installer, Docker compose, guides for macOS/Linux/Windows, a
> phone-only Termux setup, and a cardless Hugging Face Spaces path. MIT-ish free —
> runs on a laptop, an old Android, or a Pi 5.
>
> Repo: <link>
>
> Happy to answer questions about the memory design (FTS5 + facts) or the Ollama
> integration. What would you want it to do next?

Совет: постите во вторник–четверг утром по UTC, отвечайте на каждый комментарий в первые 2 часа.

## Hacker News — Show HN (EN)

**Title:** Show HN: Private AI assistant on your own hardware (Telegram + Ollama + SQLite)

**Text:**

> Hi HN! After paying for cloud assistants that read everything I type, I wanted
> one where no byte ever leaves my machine. mini-jarvis is a Telegram bot whose
> brain is a local model (Ollama) and whose memory is an SQLite file with FTS5
> recall plus durable facts.
>
> The interesting design bits:
> - Memory is two-tier: cheap keyword recall over full history + a small curated
>   fact store injected into every prompt
> - Language detection per message (RU/EN) with the reply language following yours
> - Everything is one Python package, no framework, ~800 lines with tests
>
> It understands voice (faster-whisper) and photos (llava), all local. Install is
> one script; there's a Dockerfile and a free HF Spaces path if you have no
> hardware.
>
> Repo: <link>
>
> What memory features would make this actually useful long-term?

## X / Twitter — тред из 3 постов (EN)

1/ Tired of AI assistants that read your messages and charge $20/month?

I built mini-jarvis: a private assistant that runs 100% on your own hardware.

Telegram bot. Local LLM. Long-term memory. Voice. Photos. Reminders. $0/month.

<link>

2/ The memory design is the interesting part:

- full chat history in SQLite with FTS5 keyword recall
- durable facts ("my name is…", "I live in…") injected into every prompt
- /export dumps everything it knows as JSON — your data, one file

3/ Runs on a laptop, an old Android (Termux), a Pi 5, or a free Hugging Face Space.

One command to install, docs in English and Russian.

Star it if you want local-first AI assistants to win: <link>

## Telegram-пост (RU)

**Jarvis из фильма — теперь у каждого, и он приватный**

Собрал mini-jarvis: ИИ-ассистент в Telegram, который работает целиком на вашем
железе. Никаких облаков, подписок и лимитов за $20 в месяц.

Что умеет:
— помнит вас между сессиями (имя, город, контекст месяцев назад)
— понимает голосовые и фотографии (всё локально)
— ставит напоминания и присылает их в телефон
— экспортирует всё, что о вас знает, одним файлом

Работает на ноутбуке, старом Android или Raspberry Pi. Установка — одна команда,
гайды на русском и английском, включая вариант вообще без компьютера.

Репозиторий: <link>

## Habr — план статьи (RU)

1. Проблема: облачные ассистенты читают всё и берут деньги за лимиты
2. Архитектура: Telegram long-polling → Ollama → SQLite (FTS5 + факты)
3. Двухуровневая память: почему одного векторного поиска мало для персонального бота
4. Голос и зрение локально: faster-whisper и llava на слабом железе
5. Автоопределение языка per-chat: практика i18n в промптах
6. Деплой: от Termux на телефоне до бесплатного HF Space
7. Что дальше: векторный поиск, проактивные брифинги, групповые чаты

## Где постить (календарь запуска)

| День | Действие |
|---|---|
| 1 | Reddit r/selfhosted + ответ на все комментарии |
| 2 | Reddit r/LocalLLaMA + r/opensource |
| 3 | Show HN (вторник–четверг, 7–9 UTC) |
| 4–5 | Telegram-каналы про ИИ и self-hosted, тред на X |
| 7 | Habr-статья с деталями архитектуры |
| далее | отвечать на issues в течение суток — это лучшая реклама |

## Правила честного промо

- Никогда не покупайте звёзды и не накручивайте — GitHub банит репозитории
- Не пишите «100k stars soon»: показывайте работающий продукт
- Каждый вопрос под постом — шанс на pull request в будущем
