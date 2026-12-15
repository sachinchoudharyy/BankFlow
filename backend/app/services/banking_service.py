
from app.database.repositories.cards import get_cards_by_customer
from app.database.repositories.loans import get_loans_by_customer
from app.database.repositories.service_requests import (
    get_service_requests_by_customer,
)


def get_customer_cards(customer_id: str) -> list[dict]:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    return get_cards_by_customer(customer_id) or []


def get_customer_loans(customer_id: str) -> list[dict]:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    return get_loans_by_customer(customer_id) or []


def get_customer_service_requests(customer_id: str) -> list[dict]:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    return get_service_requests_by_customer(customer_id) or []
