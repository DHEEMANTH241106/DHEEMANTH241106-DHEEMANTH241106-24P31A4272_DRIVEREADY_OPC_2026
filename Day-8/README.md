# Day 8: LIC information workforce with a supervisor

## Task
The supervisor routes requests to:

- **Catalog specialist:** dataset categories and plan names.
- **Benefits specialist:** neutral explanations of dataset-listed benefits.
- **Licensed-human support:** anonymous hand-off for personalized recommendations,
  premiums, eligibility, claims, tax, exclusions, or current terms.

The customer message is screened locally for obvious sensitive details before it is sent
to the language model. Screening is best-effort, not a guarantee. No customer profile or
conversation history is persisted.
The hand-off queue saves only a ticket ID, broad topic, timestamp, and status.

## Run and test

```powershell
python Day-8/task.py
python -m pytest Day-8/test_workforce.py -q
```

Set `GROQ_API_KEY` in the root `.env`. Screening is best-effort, not a guarantee; avoid
entering personal or confidential information.
