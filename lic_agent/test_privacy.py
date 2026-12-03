import pytest

from lic_agent.privacy import contains_sensitive_details, requires_licensed_representative


@pytest.mark.parametrize("text", [
    "My salary is Rs 50000.",
    "I have diabetes and need a plan.",
    "My phone number is 9876543210.",
    "My email is person@example.com.",
    "My policy number is 123456789012.",
    "I am 34 years old.",
])
def test_obvious_personal_details_are_screened(text):
    assert contains_sensitive_details(text)


@pytest.mark.parametrize("text", [
    "Which categories are represented in the policy catalog?",
    "What does LIC Jeevan Umang say about annual survival benefits?",
    "List plans mentioning child education.",
])
def test_general_catalog_queries_are_allowed(text):
    assert not contains_sensitive_details(text)


@pytest.mark.parametrize("text", [
    "Which policy is best for me?",
    "Can you give me a premium quote?",
    "Am I eligible for this plan?",
    "Can I claim this benefit?",
    "What tax deduction can I get?",
])
def test_personal_or_current_decisions_require_a_licensed_representative(text):
    assert requires_licensed_representative(text)
