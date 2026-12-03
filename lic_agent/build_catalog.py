"""Build a deduplicated, privacy-minimized catalog from the provided CSV dataset."""

import argparse
import csv
from pathlib import Path

from lic_agent.catalog import CATALOG_PATH, REQUIRED_FIELDS


def build_catalog(source: str | Path, destination: str | Path = CATALOG_PATH) -> int:
    source_path = Path(source).expanduser().resolve()
    destination_path = Path(destination).expanduser().resolve()
    if not source_path.is_file():
        raise FileNotFoundError(f"Source dataset not found: {source_path}")

    unique: dict[str, dict[str, str]] = {}
    with source_path.open(encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        missing = REQUIRED_FIELDS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Source dataset is missing columns: {', '.join(sorted(missing))}")
        for row_number, row in enumerate(reader, start=2):
            record = {field: (row.get(field) or "").strip() for field in REQUIRED_FIELDS}
            if not all(record.values()):
                raise ValueError(f"Source dataset row {row_number} has empty catalog fields.")
            key = record["policy_name"].casefold()
            previous = unique.get(key)
            if previous is not None and previous != record:
                raise ValueError(
                    f"Conflicting catalog metadata for {record['policy_name']} at row {row_number}."
                )
            unique[key] = record

    destination_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "plan_code",
        "policy_name",
        "policy_category",
        "sub_category",
        "policy_benefits_description",
    ]
    with destination_path.open("w", encoding="utf-8", newline="") as destination_file:
        writer = csv.DictWriter(destination_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(unique.values())
    return len(unique)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to lic_policies_ml_dataset.csv")
    parser.add_argument(
        "--output",
        type=Path,
        default=CATALOG_PATH,
        help=f"Output catalog path (default: {CATALOG_PATH})",
    )
    arguments = parser.parse_args()
    count = build_catalog(arguments.source, arguments.output)
    print(f"Wrote {count} distinct plan descriptions to {arguments.output}")
    print("Only plan code/name/category/subtype/benefit description columns were retained.")


if __name__ == "__main__":
    main()
