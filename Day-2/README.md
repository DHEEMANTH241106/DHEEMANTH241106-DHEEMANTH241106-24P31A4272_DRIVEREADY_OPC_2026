# Day 2: Prompts, rules, structured output and Python

## Task
Classify a customer's question using a Pydantic schema, then use Python to retrieve
facts from the LIC policy catalog. The model labels the request; it does not invent
policy details or provide personal recommendations.

## Run

```powershell
python -m pip install -r requirements.txt
python Day-2/task.py
```

Set `GROQ_API_KEY` in the root `.env` before running. Try questions such as:

- `What policy categories are represented?`
- `What benefits does LIC Jeevan Umang have in the dataset?`
- `Recommend the best plan for my income` (the assistant must not recommend a plan)

Policy descriptions are dataset-derived and are not official current terms, quotes,
eligibility confirmations, tax advice, or recommendations. Check current LIC documents
or ask an authorized LIC representative.
