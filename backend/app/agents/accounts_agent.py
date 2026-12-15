
from pathlib import Path

from app.graph.state import BankFlowState
from app.database.repositories.accounts import get_accounts_by_customer
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "accounts_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    ACCOUNTS_PROMPT = file.read()


def accounts_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]

    accounts = get_accounts_by_customer(customer_id)

    if not accounts:
        return {
            "agent_response": "No accounts found for your profile.",
            "status": "completed",
        }

    account_context = "\n".join(
        [
            (
                f"Account ID: {account['account_id']}, "
                f"Type: {account['account_type']}, "
                f"Balance: {account['currency']} {account['balance']}, "
                f"Status: {account['account_status']}"
            )
            for account in accounts
        ]
    )

    messages = state.get("messages", [])

    messages.append({
        "role": "user",
        "content": (
            f"Current query: {state['query']}\n\n"
            f"Verified account records:\n{account_context}"
        ),
    })

    try:
        response = groq_provider.generate_chat_response(
            system_prompt=ACCOUNTS_PROMPT,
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
                "I'm unable to retrieve your account information right now. "
                "Please try again."
            ),
            "status": "error",
            "error": "Accounts Agent failed.",
        }
