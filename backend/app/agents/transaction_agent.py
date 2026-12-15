
from pathlib import Path

from app.graph.state import BankFlowState
from app.database.repositories.transactions import (
    get_transactions_by_customer,
)
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "transaction_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    TRANSACTION_PROMPT = file.read()


def transaction_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]

    transactions = get_transactions_by_customer(
        customer_id=customer_id,
        limit=10,
    )

    if not transactions:
        return {
            "agent_response": "No transactions found for your profile.",
            "status": "completed",
        }

    transaction_context = "\n".join(
        [
            (
                f"Transaction ID: {transaction['transaction_id']}, "
                f"Date: {transaction['transaction_date']}, "
                f"Type: {transaction['transaction_type']}, "
                f"Category: {transaction['category']}, "
                f"Amount: {transaction['currency']} "
                f"{transaction['amount']}, "
                f"Merchant: {transaction['merchant_or_counterparty']}, "
                f"Status: {transaction['status']}"
            )
            for transaction in transactions
        ]
    )

    messages = list(state.get("messages", []))

    messages.append({
        "role": "user",
        "content": (
            f"Current query: {state['query']}\n\n"
            f"Verified transaction records:\n{transaction_context}"
        ),
    })

    try:
        response = groq_provider.generate_chat_response(
            system_prompt=TRANSACTION_PROMPT,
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
                "I'm unable to retrieve your transaction information "
                "right now. Please try again."
            ),
            "status": "error",
            "error": "Transaction Agent failed.",
        }
