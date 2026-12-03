"""Read a minimal policy catalog derived from the supplied LIC CSV dataset."""

import csv
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import TypedDict


ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "lic_data" / "policy_catalog.csv"
REQUIRED_FIELDS = {
    "plan_code",
    "policy_name",
    "policy_category",
    "sub_category",
    "policy_benefits_description",
}
DISCLAIMER = (
    "Dataset information only; this is not an official LIC brochure, current product list, "
    "premium quote, eligibility confirmation, or financial recommendation. Verify terms with "
    "LIC's official documents or an authorized LIC representative."
)


class Policy(TypedDict):
    plan_code: str
    policy_name: str
    policy_category: str
    sub_category: str
    policy_benefits_description: str


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


class PolicyCatalog:
    def __init__(self, path: str | Path | None = None):
        configured_path = os.getenv("LIC_DATASET_PATH", "").strip()
        self.path = Path(path or configured_path or CATALOG_PATH).expanduser().resolve()
        if not self.path.is_file():
            raise FileNotFoundError(
                f"LIC policy catalog not found: {self.path}. "
                "Restore lic_data/policy_catalog.csv or set LIC_DATASET_PATH."
            )
        with self.path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            fields = set(reader.fieldnames or [])
            missing = REQUIRED_FIELDS - fields
            if missing:
                raise ValueError(f"LIC catalog is missing required columns: {', '.join(sorted(missing))}")
            self.policies: list[Policy] = []
            seen: dict[str, Policy] = {}
            for row_number, row in enumerate(reader, start=2):
                record: Policy = {
                    "plan_code": (row.get("plan_code") or "").strip(),
                    "policy_name": (row.get("policy_name") or "").strip(),
                    "policy_category": (row.get("policy_category") or "").strip(),
                    "sub_category": (row.get("sub_category") or "").strip(),
                    "policy_benefits_description": (
                        row.get("policy_benefits_description") or ""
                    ).strip(),
                }
                if not all(record.values()):
                    raise ValueError(f"LIC catalog row {row_number} has empty required fields.")
                key = record["policy_name"].casefold()
                previous = seen.get(key)
                if previous is not None and previous != record:
                    raise ValueError(
                        f"Conflicting catalog metadata for {record['policy_name']}."
                    )
                if previous is not None:
                    continue
                seen[key] = record
                self.policies.append(record)
        if not self.policies:
            raise ValueError(f"LIC catalog is empty: {self.path}")

    def categories(self) -> list[tuple[str, list[str]]]:
        grouped: dict[str, set[str]] = defaultdict(set)
        for policy in self.policies:
            grouped[policy["policy_category"]].add(policy["policy_name"])
        return [
            (category, sorted(names))
            for category, names in sorted(grouped.items(), key=lambda item: item[0].casefold())
        ]

    def find_policy(self, query: str) -> Policy | None:
        normalized = query.strip().casefold()
        if not normalized:
            return None
        exact = next(
            (policy for policy in self.policies
             if policy["policy_name"].casefold() == normalized
             or policy["plan_code"].casefold() == normalized),
            None,
        )
        if exact:
            return exact
        matches = [
            policy for policy in self.policies
            if normalized in policy["policy_name"].casefold()
            or normalized in policy["plan_code"].casefold()
        ]
        return matches[0] if len(matches) == 1 else None

    def search(self, query: str, limit: int = 5) -> list[Policy]:
        query_tokens = _tokens(query)
        if not query_tokens:
            return []
        scored: list[tuple[int, Policy]] = []
        for policy in self.policies:
            name_tokens = _tokens(policy["policy_name"] + " " + policy["plan_code"])
            category_tokens = _tokens(policy["policy_category"] + " " + policy["sub_category"])
            benefit_tokens = _tokens(policy["policy_benefits_description"])
            score = (
                4 * len(query_tokens & name_tokens)
                + 3 * len(query_tokens & category_tokens)
                + len(query_tokens & benefit_tokens)
            )
            if score:
                scored.append((score, policy))
        scored.sort(key=lambda item: (-item[0], item[1]["policy_name"].casefold()))
        return [policy for _, policy in scored[:max(1, limit)]]

    def describe_categories(self) -> str:
        blocks = [
            f"{category} ({len(names)} dataset plan{'s' if len(names) != 1 else ''}): "
            + ", ".join(names)
            for category, names in self.categories()
        ]
        return "\n".join(blocks) + f"\n\n{DISCLAIMER}"

    def describe_policy(self, query: str) -> str:
        policy = self.find_policy(query)
        if policy is None:
            matches = self.search(query, limit=3)
            if not matches:
                return (
                    "No matching plan was found in the supplied dataset. I won't guess its "
                    "benefits or terms.\n\n" + DISCLAIMER
                )
            names = ", ".join(item["policy_name"] for item in matches)
            return f"I couldn't identify one exact plan. Dataset matches: {names}.\n\n{DISCLAIMER}"
        return (
            f"{policy['policy_name']} ({policy['plan_code']})\n"
            f"Category: {policy['policy_category']}\n"
            f"Type: {policy['sub_category']}\n"
            f"Benefits stated in the dataset: {policy['policy_benefits_description']}\n\n"
            f"{DISCLAIMER}"
        )

    def search_summary(self, query: str, limit: int = 5) -> str:
        normalized = query.strip().casefold()
        named_matches = [
            policy for policy in self.policies
            if policy["policy_name"].casefold() in normalized
            or policy["plan_code"].casefold() in normalized
        ]
        exact = self.find_policy(query)
        if exact is not None:
            results = [exact]
        elif len(named_matches) == 1:
            results = named_matches
        else:
            results = self.search(query, limit=limit)
        if not results:
            return (
                f"Search query: {query.strip()!r}\n"
                "No matching category or benefit description was found in the supplied dataset. "
                "Please try a policy name, category, or benefit keyword.\n\n" + DISCLAIMER
            )
        details = "\n\n".join(
            f"{policy['policy_name']} ({policy['plan_code']}) — "
            f"{policy['policy_category']} / {policy['sub_category']}\n"
            f"Dataset benefit summary: {policy['policy_benefits_description']}"
            for policy in results
        )
        return (
            f"Search query: {query.strip()!r}\n"
            f"Dataset matches shown: {len(results)} (up to {max(1, limit)} top matches).\n\n"
            f"{details}\n\n{DISCLAIMER}"
        )
