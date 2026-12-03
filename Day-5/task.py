"""Day 5: retrieve policy facts and keep conversation memory only in this run."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from lic_agent.assistant import SYSTEM_PROMPT, USER_GUIDE, trim_history  # noqa: E402
from lic_agent.catalog import DISCLAIMER, PolicyCatalog  # noqa: E402
from lic_agent.privacy import (  # noqa: E402
    PRIVACY_NOTICE,
    contains_sensitive_details,
    exceeds_question_limit,
    requires_licensed_representative,
)
from knowledge import PolicyKnowledge  # noqa: E402

knowledge = PolicyKnowledge()


@tool
def retrieve_policy_facts(question: str) -> str:
    """Retrieve policy category and benefit descriptions relevant to the question."""
    policies = knowledge.search(question, k=4)
    if not policies:
        return (
            f"Search question: {question.strip()!r}\n"
            "No matching catalog facts were found for this search. Do not guess; suggest "
            "trying a plan name, category, or benefit keyword."
        )
    details = "\n\n".join(
        f"{policy['policy_name']} — {policy['policy_category']} / {policy['sub_category']}: "
        f"Plan code: {policy['plan_code']}. "
        f"Dataset-listed benefits: {policy['policy_benefits_description']}"
        for policy in policies
    )
    return (
        f"Search question: {question.strip()!r}\n"
        f"Top local catalog matches returned: {len(policies)} (up to 4).\n\n"
        f"{details}\n\n{DISCLAIMER}"
    )


def main() -> None:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing. Add it to the root .env file.")
    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
    agent = create_agent(llm, tools=[retrieve_policy_facts], system_prompt=SYSTEM_PROMPT)
    catalog = PolicyCatalog()
    messages = []
    print(f"Policy retrieval: {knowledge.mode}. History is not saved between runs.")
    print(USER_GUIDE)
    while True:
        question = input("\nYou: ").strip()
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
        if exceeds_question_limit(question):
            print("Please keep questions under 1000 characters.")
            continue
        if contains_sensitive_details(question):
            print(PRIVACY_NOTICE)
            continue
        if requires_licensed_representative(question):
            print(
                "Please contact an authorized LIC representative for current or "
                "personalized guidance."
            )
            continue
        print("Searching the supplied LIC dataset for plan, category, or benefit matches...")
        messages.append(HumanMessage(question))
        result = agent.invoke({"messages": messages})
        messages = trim_history(result["messages"])
        response = messages[-1].content
        if isinstance(response, list):
            response = " ".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in response
            )
        print(f"Search complete.\nAssistant: {response}")


if __name__ == "__main__":
    main()
