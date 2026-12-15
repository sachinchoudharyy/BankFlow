
from app.graph.state import BankFlowState


def initial_state(
    customer_id: str,
    session_id: str,
    query: str,
    messages: list[dict] | None = None,
) -> BankFlowState:
    return {
        "customer_id": customer_id,
        "session_id": session_id,
        "query": query,
        "messages": messages or [],
        "intent": "general",
        "agent_response": "",
        "final_response": "",
        "status": "pending",
        "error": "",
    }
