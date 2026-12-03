# LIC policy catalog data

`policy_catalog.csv` is a compact, deduplicated catalog derived from the user's
`lic_policies_ml_dataset.csv`. It retains only plan code, plan name, category, subtype and
the dataset's benefit description. It intentionally excludes row-level age, gender, income,
smoking, medical/BMI, premiums, suitability scores, and individual policy records.

The supplied file is a dataset, not verified current LIC product documentation. Names and
descriptions in the catalog must not be presented as current official terms. The assistant
labels answers accordingly and refers questions about quotes, eligibility, exclusions, claims,
tax or product recommendations to current LIC documents or an authorized LIC representative.

To use a different CSV, set `LIC_DATASET_PATH` in `.env` to its absolute path. It must include
the same five catalog columns; fields outside those columns are ignored.

To regenerate the minimized catalog from the original dataset:

```powershell
python -m lic_agent.build_catalog "C:\path\to\lic_policies_ml_dataset.csv"
```

The export validates duplicate plan descriptions and writes only the five catalog columns.
