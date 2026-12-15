
from typing import TypedDict, Literal


class BankFlowState(TypedDict, total=False):
    # Customer identity
    customer_id: str
    session_id: str

    # User input
    query: str

    # Conversation memory
    messages: list[dict[str, str]]

    # Coordinator output
    intent: Literal[
        "accounts",
        "transactions",
        "services",
        "policy",
        "general",
    ]

    # Agent output
    agent_response: str
    final_response: str

    # Execution tracking
    status: Literal[
        "pending",
        "routed",
        "completed",
        "error",
    ]

    error: str
