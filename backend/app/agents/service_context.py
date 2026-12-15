
from typing import Literal

ServiceCategory = Literal["cards", "loans", "requests", "ambiguous"]

CATEGORY_KEYWORDS = {
    "cards": ("card", "cards", "debit", "credit"),
    "loans": ("loan", "loans", "emi"),
    "requests": ("request", "requests", "cheque", "kyc", "address"),
}


def _find_categories(text: str) -> set[str]:
    text = text.lower()
    found = set()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            found.add(category)

    return found


def resolve_service_category(
    query: str,
    messages: list[dict[str, str]] | None = None,
) -> ServiceCategory:
    # 1. Explicit category in the current query takes priority.
    current_categories = _find_categories(query.strip())

    if len(current_categories) == 1:
        return current_categories.pop()

    if len(current_categories) > 1:
        return "ambiguous"

    # 2. For follow-ups, inspect recent conversation messages.
    for message in reversed(messages or []):
        categories = _find_categories(message.get("content", ""))

        if len(categories) == 1:
            return categories.pop()

        if len(categories) > 1:
            return "ambiguous"

    # 3. No reliable category found.
    return "ambiguous"
