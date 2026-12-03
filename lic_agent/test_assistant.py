import pytest
from langchain_core.messages import AIMessage, HumanMessage

from lic_agent.assistant import trim_history


def test_history_keeps_only_recent_complete_user_turns():
    history = [
        HumanMessage("first"),
        AIMessage("first reply"),
        HumanMessage("second"),
        AIMessage("second reply"),
        HumanMessage("third"),
        AIMessage("third reply"),
    ]

    trimmed = trim_history(history, max_turns=2)

    assert [message.content for message in trimmed] == [
        "second",
        "second reply",
        "third",
        "third reply",
    ]


def test_history_limit_must_be_positive():
    with pytest.raises(ValueError, match="at least 1"):
        trim_history([], max_turns=0)
