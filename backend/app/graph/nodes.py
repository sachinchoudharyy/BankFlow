
import json
from pathlib import Path

from app.graph.state import BankFlowState
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "coordinator.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    COORDINATOR_PROMPT = file.read()


VALID_INTENTS = {
    "accounts",
    "transactions",
    "services",
    "policy",
    "general",
}




def coordinator_node(state: BankFlowState) -> dict:
    query = state.get("query", "").strip()

    if not query:
        return {
            "status": "error",
            "error": "Query cannot be empty.",
        }

    # Deterministically route cheque-book confirmations.
    history = state.get("messages", [])
    last_message = history[-1] if history else {}

    confirmation_prompt = (
        last_message.get("role") == "assistant"
        and "reply yes to submit" in last_message.get("content", "").lower()
    )

    confirmation_answers = {
        "yes", "yes confirm", "confirm", "proceed",
        "no", "cancel", "no cancel",
    }

    if confirmation_prompt and query.lower() in confirmation_answers:
        return {
            "intent": "services",
            "status": "routed",
            "error": "",
        }

    try:
        messages = list(history)

        messages.append({
            "role": "user",
            "content": query,
        })

        response = groq_provider.generate_chat_response(
            system_prompt=COORDINATOR_PROMPT,
            messages=messages,
            temperature=0,
            max_tokens=200,
        )

        result = json.loads(response)

        if not isinstance(result, dict):
            raise ValueError("Invalid JSON response format.")

        intent = result.get("intent")

        if not isinstance(intent, str) or intent not in VALID_INTENTS:
            raise ValueError("Invalid intent returned by Groq.")

        return {
            "intent": intent,
            "status": "routed",
            "error": "",
        }

    except Exception:
        return {
            "status": "error",
            "error": "Unable to process your query. Please try again.",
        }
