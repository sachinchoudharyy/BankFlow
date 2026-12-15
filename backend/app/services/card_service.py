
from app.database.repositories.cards import get_cards_by_customer


def get_customer_cards(customer_id: str) -> list[dict]:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    return get_cards_by_customer(customer_id) or []


def get_card_details(customer_id: str, card_id: str) -> dict | None:
    if not customer_id or not card_id:
        raise ValueError("Customer ID and Card ID are required")

    cards = get_customer_cards(customer_id)

    for card in cards:
        if card.get("card_id") == card_id:
            return card

    return None
