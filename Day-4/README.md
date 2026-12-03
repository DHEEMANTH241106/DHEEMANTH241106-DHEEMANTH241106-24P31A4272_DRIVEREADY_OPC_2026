# Day 4: Read-only tools and Pydantic

## Task
Validate a search query with Pydantic and read plan names, categories, and benefit
descriptions from the privacy-minimized local catalog. No customer data is collected
and no policy records are changed.

## Run

```powershell
python Day-4/task.py
```

The catalog contains 18 distinct plans derived from the supplied CSV. Pydantic rejects
empty or overly long queries. The source is a read-only policy dataset, not an
inventory or transaction database.

At startup, the tool lists supported search fields and example questions. Type `help`
to show them again or `categories` to list dataset categories. Each search result shows
the query, number of matches displayed, plan code, category, type, and dataset-listed
benefit description.

For another CSV, set `LIC_DATASET_PATH` in `.env`; the required columns are listed in
[lic_data/README.md](../lic_data/README.md). Dataset information is not official current
LIC policy documentation or a quote.
