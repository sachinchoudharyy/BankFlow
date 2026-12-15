
from pathlib import Path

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
    query = state.get("query", "").lower()

    try:
        if "card" in query:
            records = get_cards_by_customer(customer_id)

            record_context = "\n".join(
                f"Card Type: {card['card_type']}, "
                f"Network: {card['network']}, "
                f"Masked PAN: {card['masked_pan']}, "
                f"Status: {card['card_status']}"
                for card in records
            )
            record_type = "Verified card records"

        elif any(word in query for word in ["loan", "emi"]):
            records = get_loans_by_customer(customer_id)

            record_context = "\n".join(
                f"Loan Type: {loan['loan_type']}, "
                f"Outstanding: {loan['outstanding_amount']}, "
                f"EMI: {loan['emi_amount']}, "
                f"Status: {loan['loan_status']}"
                for loan in records
            )
            record_type = "Verified loan records"

        else:
            records = get_service_requests_by_customer(customer_id)

            record_context = "\n".join(
                f"Request Type: {request['request_type']}, "
                f"Status: {request['request_status']}"
                for request in records
            )
            record_type = "Verified service request records"

        if not records:
            return {
                "agent_response": "No matching records found.",
                "status": "completed",
            }

        messages = list(state.get("messages", []))

        messages.append({
            "role": "user",
            "content": (
                f"Current query: {state['query']}\n\n"
                f"{record_type}:\n{record_context}"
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
