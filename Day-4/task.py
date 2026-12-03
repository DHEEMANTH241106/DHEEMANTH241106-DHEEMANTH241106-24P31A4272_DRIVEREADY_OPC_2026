"""Day 4: validated policy queries and read-only catalog tools."""

import sys
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from lic_agent.assistant import USER_GUIDE  # noqa: E402
from lic_agent.catalog import DISCLAIMER, PolicyCatalog  # noqa: E402
from lic_agent.privacy import PRIVACY_NOTICE, contains_sensitive_details, requires_licensed_representative  # noqa: E402


class PolicyQuery(BaseModel):
    query: str = Field(min_length=2, max_length=160)


def main() -> None:
    catalog = PolicyCatalog()
    print(f"Loaded {len(catalog.policies)} distinct plans from {catalog.path.name}.")
    print("Categories represented in the dataset:")
    print(catalog.describe_categories())
    print(f"\n{USER_GUIDE}")
    while True:
        raw_query = input("\nSearch: ").strip()
        if raw_query.lower() in {"exit", "quit"}:
            break
        command = raw_query.casefold().lstrip("/")
        if command in {"help", "?"}:
            print(USER_GUIDE)
            continue
        if command in {"categories", "list categories"}:
            print(catalog.describe_categories())
            continue
        try:
            query = PolicyQuery(query=raw_query)
        except ValueError as error:
            print(f"Please enter a query between 2 and 160 characters: {error}")
            continue
        if contains_sensitive_details(query.query):
            print(PRIVACY_NOTICE)
            continue
        if requires_licensed_representative(query.query):
            print(
                "This needs current, personalized guidance from an authorized LIC "
                "representative; the dataset is not enough to answer it."
            )
            continue
        print("Searching the local LIC dataset...")
        print(catalog.search_summary(query.query))
    print(f"\n{DISCLAIMER}")


if __name__ == "__main__":
    main()
