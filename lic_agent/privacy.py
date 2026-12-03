"""Best-effort local screening for obvious personal or sensitive policy details."""

import re
from typing import Literal


HandoffTopic = Literal["benefits", "eligibility", "premium", "claims", "tax", "other"]
MAX_POLICY_QUESTION_CHARS = 1000


_SENSITIVE_PATTERNS = (
    re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"\b(?:\+?91[\s-]?)?[6-9]\d{9}\b"),
    re.compile(r"\b\d{12}\b"),
    re.compile(r"\b(?:my|our)\s+(?:salary|income|policy|policy number|policy no|aadhaar|aadhar)\b", re.I),
    re.compile(r"\b(?:my|our)\s+(?:health|medical history|medical condition|financial situation|age)\b", re.I),
    re.compile(r"\b(?:my name is|i am called|my date of birth|my dob)\b", re.I),
    re.compile(r"\bi\s+(?:earn|make)\s+(?:rs|inr|[$₹]|\d)", re.I),
    re.compile(r"\bi am\s+\d{1,3}\s*(?:years?\s*old)?\b", re.I),
    re.compile(
        r"\b(?:i have|i had|diagnosed with|suffering from|my condition is)\s+"
        r"(?:cancer|diabetes|diabetic|asthma|heart disease|kidney disease|"
        r"hypertension|blood pressure|depression|HIV)\b",
        re.I,
    ),
)

_HUMAN_HELP_PATTERNS = (
    re.compile(
        r"\b(?:recommend|recommendation|suitable|best plan|best policy|which is best|"
        r"should i (?:buy|choose|take|get|select)|which plan for me|which policy for me|"
        r"plan for me|policy for me|(?:is )?best for me|what plan suits me|what policy suits me)\b",
        re.I,
    ),
    re.compile(r"\b(?:premium|quote|price|cost|how much|return rate|investment returns?)\b", re.I),
    re.compile(r"\b(?:eligible|eligibility|underwriting|medical test)\b", re.I),
    re.compile(r"\b(?:claim|claims|claim settlement)\b", re.I),
    re.compile(r"\b(?:tax|80c|10-10d|tax deduction)\b", re.I),
    re.compile(
        r"\b(?:exclusion|excluded|waiting period|current terms|latest policy|available now|"
        r"currently available)\b",
        re.I,
    ),
)

PRIVACY_NOTICE = (
    "For your privacy, don't share names, contact details, income, health information, "
    "identity numbers, or policy/account numbers here. Please contact LIC through its "
    "official channels or an authorized representative for personal questions."
)


def contains_sensitive_details(text: str) -> bool:
    return any(pattern.search(text) for pattern in _SENSITIVE_PATTERNS)


def exceeds_question_limit(text: str) -> bool:
    return len(text) > MAX_POLICY_QUESTION_CHARS


def requires_licensed_representative(text: str) -> bool:
    return any(pattern.search(text) for pattern in _HUMAN_HELP_PATTERNS)


def handoff_topic(text: str) -> HandoffTopic:
    normalized = text.casefold()
    if any(term in normalized for term in ("premium", "quote", "price", "cost", "how much")):
        return "premium"
    if any(term in normalized for term in ("eligible", "eligibility", "underwriting", "medical test")):
        return "eligibility"
    if any(term in normalized for term in ("claim", "claims")):
        return "claims"
    if any(term in normalized for term in ("tax", "80c", "10-10d")):
        return "tax"
    if any(term in normalized for term in ("benefit", "benefits", "cover", "coverage")):
        return "benefits"
    return "other"
