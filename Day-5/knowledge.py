"""Keyword retrieval over the minimized LIC policy catalog."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lic_agent.catalog import Policy, PolicyCatalog  # noqa: E402


class PolicyKnowledge:
    def __init__(self, catalog: PolicyCatalog | None = None):
        self.catalog = catalog or PolicyCatalog()
        self.mode = "local catalog keyword retrieval"

    def search(self, question: str, k: int = 3) -> list[Policy]:
        return self.catalog.search(question, limit=k)
