"""Small, read-only tools that expose only catalog-level policy information."""

from langchain_core.tools import tool

from lic_agent.catalog import PolicyCatalog

_catalog: PolicyCatalog | None = None


def get_catalog() -> PolicyCatalog:
    global _catalog
    if _catalog is None:
        _catalog = PolicyCatalog()
    return _catalog


@tool
def list_policy_categories() -> str:
    """List policy categories and plan names represented in the supplied LIC dataset."""
    return get_catalog().describe_categories()


@tool
def explain_policy(policy_name: str) -> str:
    """Explain a specific policy's dataset-listed category and benefits. Not a quote or advice."""
    return get_catalog().describe_policy(policy_name)


@tool
def search_policies(query: str) -> str:
    """Search the dataset for policy categories, plan names, and benefit keywords."""
    return get_catalog().search_summary(query)


POLICY_TOOLS = [list_policy_categories, explain_policy, search_policies]
