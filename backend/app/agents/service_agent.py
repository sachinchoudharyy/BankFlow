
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
    query = state.get("query", "").strip().lower()
    history = state.get("messages", [])

    try:
        # Determine service category from current query first.
        if any(word in query for word in ["card", "debit", "credit"]):
            category = "cards"

        elif any(word in query for word in ["loan", "emi"]):
            category = "loans"

        elif any(word in query for word in ["request", "cheque", "kyc", "address"]):
            category = "requests"

        else:
            # Use recent conversation context for follow-up queries.
            previous_user_messages = [
                message["content"].lower()
                for message in history
                if message.get("role") == "user"
            ]

            recent_context = " ".join(previous_user_messages[-3:])

            if any(word in recent_context for word in ["card", "debit", "credit"]):
                category = "cards"

            elif any(word in recent_context for word in ["loan", "emi"]):
                category = "loans"

            else:
                category = "requests"

        # Fetch verified records for the authenticated customer.
        if category == "cards":
            records = get_cards_by_customer(customer_id)

            record_context = "\n".join(
                f"Card Type: {card['card_type']}, "
                f"Network: {card['network']}, "
                f"Masked PAN: {card['masked_pan']}, "
                f"Status: {card['card_status']}"
                for card in records
            )
            record_type = "Verified card records"

        elif category == "loans":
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

        messages = list(history)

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
