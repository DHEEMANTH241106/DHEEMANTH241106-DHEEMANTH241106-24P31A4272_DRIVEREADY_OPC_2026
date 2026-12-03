"""Day 3: a tool-using LIC policy assistant with conversation history."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_groq import ChatGroq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from lic_agent.assistant import SYSTEM_PROMPT, USER_GUIDE, trim_history  # noqa: E402
from lic_agent.catalog import PolicyCatalog  # noqa: E402
from lic_agent.privacy import (  # noqa: E402
    PRIVACY_NOTICE,
    contains_sensitive_details,
    exceeds_question_limit,
    requires_licensed_representative,
)
from lic_agent.tools import POLICY_TOOLS  # noqa: E402


def main() -> None:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing. Add it to the root .env file.")
    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
    agent = create_agent(llm, tools=POLICY_TOOLS, system_prompt=SYSTEM_PROMPT)
    history = []
    catalog = PolicyCatalog()
    print("LIC policy information assistant")
    print(USER_GUIDE)
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit", "bye"}:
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
        previous_count = len(history)
        history.append(HumanMessage(question))
        result = agent.invoke({"messages": history})
        for message in result["messages"][previous_count + 1:]:
            if isinstance(message, AIMessage) and message.tool_calls:
                for call in message.tool_calls:
                    print(f"   [tool] {call['name']}({call['args']})")
            elif isinstance(message, ToolMessage):
                print(f"   [catalog] {str(message.content)[:180].replace(chr(10), ' | ')}")
        history = trim_history(result["messages"])
        response = history[-1].content
        if isinstance(response, list):
            response = " ".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in response
            )
        print(f"Search complete.\nAssistant: {response}")


if __name__ == "__main__":
    main()
