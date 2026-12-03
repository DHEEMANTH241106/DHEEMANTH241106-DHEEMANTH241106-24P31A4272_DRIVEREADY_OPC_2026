# Day 6: LIC information workflow with LangGraph

## Task
Route a question through a fixed graph: classify the request, retrieve catalog facts
or return a safe limitation, and write a short answer. Premium quotes, personal
recommendations, eligibility, claims, tax and current-term questions are explicitly
routed away from dataset-based answers.

The graph holds only the current question and retrieved facts; it does not persist
conversation history or customer profiles.

## Run

```powershell
python -m pip install -r requirements.txt
python Day-6/task.py
```

Set `GROQ_API_KEY` in the root `.env`. See [the catalog notes](../lic_data/README.md)
for the exact source limitations.
