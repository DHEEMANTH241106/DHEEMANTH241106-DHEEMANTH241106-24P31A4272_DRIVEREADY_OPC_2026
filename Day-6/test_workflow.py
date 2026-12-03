import sys
from pathlib import Path

from langchain_core.messages import AIMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Day-6"))

from lic_agent.catalog import PolicyCatalog  # noqa: E402
from task import Understanding, build_app  # noqa: E402


class FakeRouter:
    def __init__(self, result):
        self.result = result
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        return self.result


class FakeLLM:
    def __init__(self, intent="categories", search_terms=""):
        self.router = FakeRouter(Understanding(intent=intent, search_terms=search_terms))
        self.calls = 0

    def with_structured_output(self, schema):
        return self.router

    def invoke(self, messages):
        self.calls += 1
        return AIMessage(content="Dataset-based result.")


def test_categories_route_retrieves_catalog_before_response():
    llm = FakeLLM()
    app = build_app(llm, PolicyCatalog())

    result = app.invoke({"question": "List categories"})

    assert result["intent"] == "categories"
    assert "Term Assurance" in result["facts"]
    assert llm.calls == 1


def test_sensitive_question_is_blocked_before_llm_and_not_persisted():
    llm = FakeLLM()
    app = build_app(llm, PolicyCatalog())

    result = app.invoke({"question": "My income is Rs 50000 and I have diabetes."})

    assert result["intent"] == "privacy_block"
    assert "don't share" in result["reply"]
    assert llm.router.calls == 0
    assert llm.calls == 0
