# Drive Ready – AI Agents | One Person Company (OPC) 2026
**GitHub repository:** `DHEEMANTH241106-DHEEMANTH241106-24P31A4272_DRIVEREADY_OPC_2026`

Daily tasks for the **One Person Company** AI Agents training program
(Department of Technical Training, Aditya University, 23 Nov – 5 Dec 2026).

## Project: LIC Policy Information Assistant

This project helps LIC customers and agents explore policy categories and
dataset-listed benefit descriptions. The assistant uses a small catalog derived
from the supplied `lic_policies_ml_dataset.csv`; it does not treat the dataset as
an official or current LIC product brochure.

The source contains example-level financial, demographic, and health-related
fields. The project keeps only distinct plan codes, names, categories, subtypes,
and benefit descriptions in `lic_data/policy_catalog.csv`. It does not use
individual records, premiums, suitability scores, or health/income data.
It provides education only: no policy recommendations, eligibility decisions,
premium quotes, claims decisions, or tax advice. Verify product details with
current LIC documents or an authorized LIC representative.

## Progress

| Day | Topic | What I built |
|-----|-------|--------------|
| [Day-1](Day-1/) | How LLMs work and your first API call | First LIC-information assistant LLM call |
| [Day-2](Day-2/) | Prompts, rules, JSON and Python basics | Safe question classification with structured output |
| [Day-3](Day-3/) | Chat history and your first AI agent | Dataset-backed policy lookup tools and chat history |
| [Day-4](Day-4/) | Tools and Pydantic | Validated policy queries and catalog lookups |
| [Day-5](Day-5/) | Memory and RAG | Catalog retrieval without saving sensitive customer details |
| [Day-6](Day-6/) | Workflows with LangGraph | Understand → retrieve → respond |
| [Day-7](Day-7/) | Human hand-offs | Anonymous tickets for questions needing a licensed person |
| [Day-8](Day-8/) | An AI workforce with a supervisor | Catalog, benefits and customer-support specialists |
| [Day-9](Day-9/) | Capstone: Telegram | **Full product:** Telegram text/voice policy information and human hand-off |
| Day-10 | Planned: reliable, safe and affordable assistant | LIC-specific retries, guardrails and token tracking |
| Day-11 | Planned: test and evaluation | Catalog-grounded response tests and scorecard |
| Day-12 | Planned: demo day | LIC information assistant demo and presentation |

## Tech stack (all free)

| Part | Tool |
|---|---|
| LLM | Groq API (free tier) |
| Speech-to-text | Groq Whisper |
| Framework | LangChain + LangGraph |
| Data | Deduplicated local CSV catalog |
| Channel | Optional Telegram Bot API |
| Tests | pytest |
| Language | Python 3.10+ |

## Setup (once)

```bash
git clone <this-repo-url>
cd <repo-folder>
python -m venv venv
# Windows Command Prompt:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Groq API key if you want LLM-generated
responses. Catalog lookups work directly from the included LIC policy catalog.
`.env` is listed in `.gitignore`, so API keys are not uploaded to GitHub.
For a Telegram bot, configure `TELEGRAM_BOT_TOKEN` and optionally `OWNER_CHAT_ID`.
Voice messages are sent to Groq for transcription; do not send personal health,
income, identity, or policy-account information.

Run the install command from the repo root whenever you use a new Python
environment. `python -m pip` ensures the packages are installed for the same
Python interpreter used to run the tasks.

Then run any day's task from the repo root, for example:

```bash
python Day-1/task.py
```

Days 7–9 are separate runnable projects that build on the LIC catalog and tools:

```bash
python Day-7/task.py   # Anonymous hand-off tickets
python Day-8/task.py   # Supervisor and LIC information specialists
python Day-9/task.py   # Telegram capstone (requires Telegram configuration)
```

Use the virtual environment appropriate to your operating system. On Windows,
for example, replace `python` above with `.\venv\Scripts\python.exe`.
