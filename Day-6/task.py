"""Day 6: a predictable LangGraph workflow for LIC policy information."""

import os
import sys
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from lic_agent.assistant import USER_GUIDE  # noqa: E402
from lic_agent.catalog import DISCLAIMER, PolicyCatalog  # noqa: E402
from lic_agent.privacy import (  # noqa: E402
    PRIVACY_NOTICE,
    contains_sensitive_details,
    exceeds_question_limit,
    requires_licensed_representative,
)

Intent = Literal["categories", "policy_details", "benefits", "unsupported", "general"]


class Understanding(BaseModel):
    intent: Intent
    search_terms: str = Field(description="Short policy catalog search terms")


class State(TypedDict, total=False):
    question: str
    intent: str
    search_terms: str
    facts: str
    reply: str


def build_app(llm, catalog: PolicyCatalog | None = None):
    policy_catalog = catalog or PolicyCatalog()
    router = llm.with_structured_output(Understanding)

    def understand(state: State) -> dict:
        result: Understanding = router.invoke([
            SystemMessage(
                "Classify an LIC information question as categories, policy_details, benefits, "
                "unsupported, or general. Route personalized recommendations, premium quotes, "
                "eligibility, claims, tax, exclusions, or current-policy questions to unsupported. "
                "Do not answer the question. Return concise catalog search terms."
            ),
            HumanMessage(state["question"]),
        ])
        return {"intent": result.intent, "search_terms": result.search_terms}

    def privacy_guard(state: State) -> dict:
        if exceeds_question_limit(state["question"]):
            return {
                "intent": "unsupported",
                "facts": "Please keep policy questions under 1000 characters.",
            }
        if contains_sensitive_details(state["question"]):
            return {"intent": "privacy_block", "facts": PRIVACY_NOTICE}
        if requires_licensed_representative(state["question"]):
            return {
                "intent": "unsupported",
                "facts": (
                    "This dataset cannot verify current premiums, eligibility, exclusions, "
                    "claims, tax treatment, or which plan suits a person. Please check current "
                    "official LIC documents or contact an authorized LIC representative."
                ),
            }
        return {}

    def retrieve(state: State) -> dict:
        if state["intent"] == "categories":
            facts = policy_catalog.describe_categories()
        else:
            facts = policy_catalog.search_summary(state.get("search_terms") or state["question"])
        return {"facts": facts}

    def unsupported(_: State) -> dict:
        return {
            "facts": (
                "This dataset cannot verify current premiums, eligibility, exclusions, claims, "
                "tax treatment, or which plan suits a person. Please check current official LIC "
                "documents or contact an authorized LIC representative."
            )
        }

    def general(_: State) -> dict:
        return {
            "facts": (
                "I can list categories represented in the dataset, explain a plan's listed "
                "benefit summary, or search for a benefit keyword."
            )
        }

    def respond(state: State) -> dict:
        if state.get("intent") in {"privacy_block", "unsupported"}:
            return {"reply": state["facts"]}
        response = llm.invoke([
            SystemMessage(
                "Write a concise educational answer based only on the supplied facts. "
                "Do not add product, premium, eligibility, legal, tax, or recommendation claims. "
                "Say the data is not official current LIC documentation. State what was searched, "
                "identify matching plan names and codes from the facts, and summarize only the "
                "listed category, type, and relevant benefits. If no match exists, say so and "
                "suggest a plan name, category, or benefit keyword to try."
            ),
            HumanMessage(f"Question: {state['question']}\nFACTS:\n{state['facts']}\n\n{DISCLAIMER}"),
        ])
        content = response.content
        if not isinstance(content, str):
            content = " ".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in content
            )
        return {"reply": content}

    graph = StateGraph(State)
    graph.add_node("privacy_guard", privacy_guard)
    graph.add_node("understand", understand)
    graph.add_node("retrieve", retrieve)
    graph.add_node("unsupported", unsupported)
    graph.add_node("general", general)
    graph.add_node("respond", respond)
    graph.add_edge(START, "privacy_guard")
    graph.add_conditional_edges(
        "privacy_guard",
        lambda state: "respond" if state.get("intent") == "privacy_block" else "understand",
        ["respond", "understand"],
    )
    graph.add_conditional_edges(
        "understand",
        lambda state: state["intent"],
        {
            "categories": "retrieve",
            "policy_details": "retrieve",
            "benefits": "retrieve",
            "unsupported": "unsupported",
            "general": "general",
        },
    )
    graph.add_edge("retrieve", "respond")
    graph.add_edge("unsupported", "respond")
    graph.add_edge("general", "respond")
    graph.add_edge("respond", END)
    return graph.compile()


def main() -> None:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing. Add it to the root .env file.")
    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
    app = build_app(llm)
    catalog = PolicyCatalog()
    print("LIC policy workflow ready. Conversation state is held in memory only.")
    print(USER_GUIDE)
    config = {"configurable": {"thread_id": "local-console"}}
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
        print("Checking the request and searching the supplied LIC dataset if it is in scope...")
        result = app.invoke({"question": question}, config)
        print(f"[workflow] {result['intent']}")
        print(f"Search complete.\nAssistant: {result['reply']}")


if __name__ == "__main__":
    main()
