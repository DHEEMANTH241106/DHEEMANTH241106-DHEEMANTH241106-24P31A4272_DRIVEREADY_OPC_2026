# Day 5: Retrieval-augmented policy information

## Task
Retrieve relevant plan descriptions from the local LIC policy catalog before the agent
answers. Retrieval is deterministic keyword matching over 18 deduplicated plan records;
it requires no embedding download or external vector database.

The last six conversation turns are kept only in the running process and are not written to disk.
The assistant explicitly avoids asking for or saving health, income, identity, or
policy-account details.

## What you can ask

The assistant searches plan names and codes, policy categories and sub-types, and keywords
in the dataset-listed benefit descriptions. Try `help` in the chat for examples, or type
`categories` to list the categories and plans without an LLM search. Include a plan name,
category, or benefit keyword for more focused results. The assistant shows the dataset
matches and explains which listed fields support its answer; it asks for clarification
when a request is too broad or several plans could match.

The dataset does not establish current product terms, premiums, eligibility, exclusions,
claims, tax treatment, or personal suitability.

## Run

```powershell
python -m pip install -r requirements.txt
python Day-5/task.py
```

Set `GROQ_API_KEY` in the root `.env`. Example questions: `Which plans mention retirement
income?`, `What is stated for LIC Jeevan Tarun?`, and `What is the current premium?` (the
dataset cannot provide an official quote).
