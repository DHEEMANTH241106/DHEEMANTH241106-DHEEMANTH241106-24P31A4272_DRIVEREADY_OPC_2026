# Day 9: Telegram LIC policy information assistant

## Features

- Answers customer questions through the Day 8 policy-information workforce.
- `/help` explains searchable catalog fields and gives example questions.
- `/categories` lists the plan categories represented in the local catalog without
  sending the request to an LLM.
- For text questions, the bot tells the user when it is checking scope/searching, then
  identifies dataset matches and the fields used in the response.
- Text questions are sent to Groq for processing; the local privacy screen blocks some
  obvious sensitive details but cannot guarantee detection.
- `/pending` lets the configured support contact accept or close anonymous human
  hand-off tickets. Tickets contain only an ID, topic, timestamp, and status.
- Voice transcription is **opt-in per Telegram session**. `/voice_notice` explains that
  audio and transcript are sent to Groq; `/voice_consent` enables it and `/voice_stop`
  disables it. The notice must be opened before consent is accepted.

## Configure and run

1. Copy `.env.example` to `.env`.
2. Set `GROQ_API_KEY` and create a Telegram bot with `@BotFather`; set
   `TELEGRAM_BOT_TOKEN`.
3. Optionally set `OWNER_CHAT_ID` to the trusted LIC support contact's Telegram chat ID.
4. Run from the repository root:

```powershell
python -m pip install -r requirements.txt
python Day-9/task.py
```

The assistant uses the local catalog. It does not provide personal recommendations,
premium quotes, eligibility/claim decisions, tax guidance, or verified current product
terms. Do not send personal or confidential information.
