"""Day 8: supervisor delegates questions to LIC information specialists."""

import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Day-7"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
load_dotenv(ROOT / ".env")

from lic_agent.assistant import USER_GUIDE  # noqa: E402
from lic_agent.catalog import PolicyCatalog  # noqa: E402
from workforce import get_workforce  # noqa: E402


def main() -> None:
    workforce = get_workforce()
    catalog = PolicyCatalog()
    print("LIC supervisor is ready: catalog, benefits and licensed-human support.")
    print("Questions are sent to Groq for routing.")
    print(USER_GUIDE)
    while True:
        question = input("\nYou (or 'exit'): ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        command = question.casefold().lstrip("/")
        if command in {"help", "?"}:
            print(USER_GUIDE)
            continue
        if command in {"categories", "list categories"}:
            print(catalog.describe_categories())
            continue
        print("Checking the request and searching the supplied LIC dataset if it is in scope...")
        result = workforce.invoke(question)
        print(f"[supervisor -> {result['intent']}]")
        print(f"Search complete.\nAssistant: {result['reply']}")


if __name__ == "__main__":
    main()
