
from typing import Literal


ServiceCategory = Literal["cards", "loans", "requests", "ambiguous"]


def resolve_service_category(
    query: str,
    messages: list[dict[str, str]] | None = None,
) -> ServiceCategory:
    query = query.strip().lower()
    messages = messages or []

    if not query:
        return "ambiguous"

    # Explicit category keywords in the current query take priority.
    if any(word in query for word in ["card", "debit", "credit"]):
        return "cards"

    if any(word in query for word in ["loan", "emi"]):
        return "loans"

    if any(word in query for word in [
        "request", "cheque", "kyc", "address"
    ]):
        return "requests"

    # Resolve follow-ups using the most recent relevant user message.
    for message in reversed(messages):
        if message.get("role") != "user":
            continue

        previous_query = message.get("content", "").lower()

        if any(word in previous_query for word in [
            "card", "debit", "credit"
        ]):
            return "cards"

        if any(word in previous_query for word in ["loan", "emi"]):
            return "loans"

        if any(word in previous_query for word in [
            "request", "cheque", "kyc", "address"
        ]):
            return "requests"

    return "ambiguous"
