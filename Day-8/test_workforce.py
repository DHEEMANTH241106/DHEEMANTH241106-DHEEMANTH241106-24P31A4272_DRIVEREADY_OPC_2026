from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Day-7"))

from handoff import HandoffQueue  # noqa: E402
from workforce import LICWorkforce, RoutingDecision  # noqa: E402


class FakeRouter:
    def __init__(self, intent, topic="other"):
        self.result = RoutingDecision(intent=intent, topic=topic)
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        return self.result


class FakeLLM:
    def __init__(self, intent, topic="other"):
        self.router = FakeRouter(intent, topic)

    def with_structured_output(self, schema):
        return self.router


def test_licensed_help_route_creates_anonymous_ticket(tmp_path):
    llm = FakeLLM("licensed_help", "eligibility")
    queue = HandoffQueue(tmp_path / "handoffs.json")
    workforce = LICWorkforce(llm=llm, handoff_queue=queue)

    result = workforce.invoke("Please help with policy eligibility.")

    assert result["intent"] == "licensed_help"
    assert result["ticket_id"]
    assert queue.list_tickets("pending")[0].topic == "eligibility"


def test_sensitive_question_is_blocked_before_llm_receives_it(tmp_path):
    llm = FakeLLM("general")
    workforce = LICWorkforce(
        llm=llm,
        handoff_queue=HandoffQueue(tmp_path / "handoffs.json"),
    )

    result = workforce.invoke("My salary is Rs 50000 and my phone is 9876543210.")

    assert result["intent"] == "privacy_block"
    assert llm.router.calls == 0
    assert not (tmp_path / "handoffs.json").exists()


def test_premium_question_is_handed_off_without_llm_call(tmp_path):
    llm = FakeLLM("general")
    queue = HandoffQueue(tmp_path / "handoffs.json")
    workforce = LICWorkforce(llm=llm, handoff_queue=queue)

    result = workforce.invoke("Can you give me a premium quote?")

    assert result["intent"] == "licensed_help"
    assert result["topic"] == "premium"
    assert llm.router.calls == 0
    assert queue.list_tickets("pending")[0].topic == "premium"


def test_personal_recommendation_is_handed_off_without_llm_call(tmp_path):
    llm = FakeLLM("general")
    queue = HandoffQueue(tmp_path / "handoffs.json")
    workforce = LICWorkforce(llm=llm, handoff_queue=queue)

    result = workforce.invoke("Which policy is best for me?")

    assert result["intent"] == "licensed_help"
    assert result["topic"] == "other"
    assert llm.router.calls == 0
