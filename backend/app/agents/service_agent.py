
from pathlib import Path

from app.agents.service_context import resolve_service_category
from app.agents.record_resolver import resolve_record
from app.graph.state import BankFlowState
from app.database.repositories.cards import get_cards_by_customer
from app.database.repositories.loans import get_loans_by_customer
from app.database.repositories.service_requests import (
    get_service_requests_by_customer,
)
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "service_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    SERVICE_PROMPT = file.read()


def service_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]
    query = state.get("query", "").strip()
    history = state.get("messages", [])

    try:
        category = resolve_service_category(query, history)

        if category == "ambiguous":
            return {
                "agent_response": (
                    "Could you clarify whether you're asking about "
                    "your card, loan, or service request?"
                ),
                "status": "completed",
            }

        if category == "cards":
            records = get_cards_by_customer(customer_id)
            id_field = "card_id"
            status_field = "card_status"

        elif category == "loans":
            records = get_loans_by_customer(customer_id)
            id_field = "loan_id"
            status_field = "loan_status"

        else:
            records = get_service_requests_by_customer(customer_id)
            id_field = "request_id"
            status_field = "request_status"

        result = resolve_record(category, records, query)

        if result["status"] == "not_found":
            return {
                "agent_response": "No matching banking record was found.",
                "status": "completed",
            }

        if result["status"] != "selected":
            return {
                "agent_response": (
                    "I found multiple possible records. "
                    "Could you specify which one you mean?"
                ),
                "status": "completed",
            }

        selected_record = result["record"]

        record_context = (
            f"Verified {category} record:\n"
            f"{id_field}: {selected_record[id_field]}\n"
            f"{status_field}: {selected_record[status_field]}\n"
            f"Record details: {selected_record}"
        )

        messages = list(history)
        messages.append({
            "role": "user",
            "content": (
                f"Current query: {query}\n\n"
                f"{record_context}"
            ),
        })

        response = groq_provider.generate_chat_response(
            system_prompt=SERVICE_PROMPT,
            messages=messages,
            temperature=0,
            max_tokens=500,
        )

        return {
            "agent_response": response,
            "status": "completed",
        }

    except Exception:
        return {
            "agent_response": (
                "I'm unable to retrieve your banking service information "
                "right now. Please try again."
            ),
            "status": "error",
            "error": "Service Agent failed.",
        }
