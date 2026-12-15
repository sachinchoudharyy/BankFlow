
from app.graph.state import BankFlowState


def route_by_intent(state: BankFlowState) -> str:
    if state.get("status") == "error":
        return "error"

    intent = state.get("intent", "general")

    if intent == "accounts":
        return "accounts"

    if intent == "transactions":
        return "transactions"

    if intent == "services":
        return "services"

    if intent == "policy":
        return "policy"

    if intent == "general":
        return "general"

    return "error"
