import csv
from pathlib import Path

import pytest

from lic_agent.catalog import DISCLAIMER, PolicyCatalog


def _write_catalog(path: Path, rows: list[dict[str, str]]) -> None:
    fields = [
        "plan_code",
        "policy_name",
        "policy_category",
        "sub_category",
        "policy_benefits_description",
    ]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def catalog(tmp_path: Path) -> PolicyCatalog:
    path = tmp_path / "policies.csv"
    _write_catalog(path, [
        {
            "plan_code": "TEST-1",
            "policy_name": "Example Term Cover",
            "policy_category": "Term Assurance",
            "sub_category": "Pure Risk",
            "policy_benefits_description": "Life cover during the policy term.",
        },
        {
            "plan_code": "TEST-2",
            "policy_name": "Example Health Cover",
            "policy_category": "Health Insurance",
            "sub_category": "Medical Cover",
            "policy_benefits_description": "Fixed benefit for listed hospital events.",
        },
    ])
    return PolicyCatalog(path)


def test_categories_and_names_are_derived_from_catalog(catalog: PolicyCatalog):
    assert catalog.categories() == [
        ("Health Insurance", ["Example Health Cover"]),
        ("Term Assurance", ["Example Term Cover"]),
    ]


def test_policy_detail_contains_dataset_fact_and_disclaimer(catalog: PolicyCatalog):
    result = catalog.describe_policy("TEST-1")

    assert "Life cover during the policy term" in result
    assert DISCLAIMER in result
    assert "premium quote" in result


def test_unknown_policy_does_not_make_up_details(catalog: PolicyCatalog):
    result = catalog.describe_policy("Imaginary Plan")

    assert "No matching plan was found" in result
    assert "won't guess" in result


def test_catalog_rejects_missing_required_fields(tmp_path: Path):
    path = tmp_path / "invalid.csv"
    path.write_text("policy_name,policy_category\nPlan,Term\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing required columns"):
        PolicyCatalog(path)


def test_bundled_catalog_has_expected_categories_and_plans():
    catalog = PolicyCatalog()

    assert len(catalog.policies) == 18
    assert {category for category, _ in catalog.categories()} == {
        "Children",
        "Endowment",
        "Health Insurance",
        "Money Back",
        "Pension & Annuity",
        "Term Assurance",
        "ULIP",
        "Whole Life",
    }


def test_bundled_catalog_finds_child_education_benefits():
    results = PolicyCatalog().search("child education milestone")

    assert any(policy["policy_name"] == "LIC New Children's Money Back Plan" for policy in results)


def test_search_summary_prefers_one_named_plan_to_similar_names():
    result = PolicyCatalog().search_summary("LIC Jeevan Utsav")

    assert "LIC Jeevan Utsav" in result
    assert "LIC Jeevan Labh" not in result


def test_search_summary_shows_match_count_and_plan_code(catalog: PolicyCatalog):
    result = catalog.search_summary("Example Term Cover")

    assert "Search query: 'Example Term Cover'" in result
    assert "Dataset matches shown: 1" in result
    assert "TEST-1" in result
    assert "Life cover during the policy term" in result
