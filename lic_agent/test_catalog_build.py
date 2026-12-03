import csv
from pathlib import Path

import pytest

from lic_agent.build_catalog import build_catalog


def _write_source(path: Path, rows: list[dict[str, str]]) -> None:
    fields = [
        "policy_record_id",
        "plan_code",
        "policy_name",
        "policy_category",
        "sub_category",
        "annual_income_inr",
        "bmi",
        "suitability_score",
        "policy_benefits_description",
    ]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_build_catalog_deduplicates_and_drops_person_level_columns(tmp_path):
    source = tmp_path / "source.csv"
    output = tmp_path / "catalog.csv"
    base = {
        "plan_code": "LIC_001",
        "policy_name": "Example Plan",
        "policy_category": "Endowment",
        "sub_category": "Savings",
        "policy_benefits_description": "Example benefits.",
    }
    _write_source(source, [
        {**base, "policy_record_id": "ROW-1", "annual_income_inr": "100000",
         "bmi": "22.0", "suitability_score": "99"},
        {**base, "policy_record_id": "ROW-2", "annual_income_inr": "200000",
         "bmi": "25.0", "suitability_score": "55"},
    ])

    count = build_catalog(source, output)

    with output.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        assert set(reader.fieldnames or []) == {
            "plan_code",
            "policy_name",
            "policy_category",
            "sub_category",
            "policy_benefits_description",
        }
    assert count == 1
    assert len(rows) == 1
    assert "annual_income_inr" not in rows[0]


def test_build_catalog_rejects_conflicting_plan_descriptions(tmp_path):
    source = tmp_path / "source.csv"
    base = {
        "plan_code": "LIC_001",
        "policy_name": "Example Plan",
        "policy_category": "Endowment",
        "sub_category": "Savings",
    }
    _write_source(source, [
        {**base, "policy_record_id": "ROW-1", "annual_income_inr": "1",
         "bmi": "1", "suitability_score": "1", "policy_benefits_description": "First."},
        {**base, "policy_record_id": "ROW-2", "annual_income_inr": "2",
         "bmi": "2", "suitability_score": "2", "policy_benefits_description": "Changed."},
    ])

    with pytest.raises(ValueError, match="Conflicting catalog metadata"):
        build_catalog(source, tmp_path / "catalog.csv")
