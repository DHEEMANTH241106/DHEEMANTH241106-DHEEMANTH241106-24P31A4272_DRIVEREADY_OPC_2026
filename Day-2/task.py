"""Day 2: classify policy questions into validated, structured data."""

import os
import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from lic_agent.catalog import PolicyCatalog  # noqa: E402
from lic_agent.privacy import (  # noqa: E402
    PRIVACY_NOTICE,
    contains_sensitive_details,
    exceeds_question_limit,
    requires_licensed_representative,
)


class PolicyQuestion(BaseModel):
    question_type: Literal["categories", "benefits", "policy_details", "other"]
    search_terms: str = Field(description="Short catalog search terms from the user's question")


def main() -> None:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing. Add it to the root .env file.")

    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
    parser = llm.with_structured_output(PolicyQuestion)
    catalog = PolicyCatalog()
    print("Ask about LIC policy categories, plan names, or dataset-listed benefits.")
    print("The assistant does not provide recommendations, quotes, or eligibility decisions.")
    while True:
        question = input("\nQuestion (or 'exit'): ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        if exceeds_question_limit(question):
            print("Please keep questions under 1000 characters.")
            continue
        if contains_sensitive_details(question):
            print(PRIVACY_NOTICE)
            continue
        if requires_licensed_representative(question):
            print(
                "This needs current, personalized guidance from an authorized LIC "
                "representative; the dataset is not enough to answer it."
            )
            continue
        result: PolicyQuestion = parser.invoke([
            SystemMessage(
                "Classify an LIC policy-information question. Return only the allowed type "
                "and concise search terms. Do not answer the question or provide advice."
            ),
            HumanMessage(question),
        ])
        if result.question_type == "categories":
            facts = catalog.describe_categories()
        else:
            facts = catalog.search_summary(result.search_terms or question)
        print(f"[validated query] {result.model_dump()}")
        print(f"\nAssistant: {facts}")


if __name__ == "__main__":
    main()
