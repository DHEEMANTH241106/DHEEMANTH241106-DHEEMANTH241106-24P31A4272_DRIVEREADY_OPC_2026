# Day 3: Chat history and your first LIC information agent

## Task
Build a LangChain agent with three read-only catalog tools: list policy categories,
explain a named policy, and search benefits. The chat loop keeps message history,
but caps it at the most recent six turns and does not create persistent customer profiles.

## Run

```powershell
python -m pip install -r requirements.txt
python Day-3/task.py
```

Set `GROQ_API_KEY` in the root `.env`. Try `list the categories`, `explain LIC Jeevan
Utsav`, or `search for child education benefits`. Do not enter personal health, income,
identity, or policy-account information.

The assistant gives dataset-derived descriptions only. It must not recommend plans,
quote premiums, or establish eligibility or current policy terms.
