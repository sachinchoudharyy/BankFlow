
from app.database.repositories.transactions import (
    get_transactions_by_customer,
)


def get_customer_transactions(
    customer_id: str,
    limit: int = 20,
) -> list[dict]:
    """Fetch recent transactions for a customer."""

    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")

    return get_transactions_by_customer(customer_id, limit=limit) or []


def get_transaction_details(
    customer_id: str,
    transaction_id: str,
) -> dict | None:
    """Fetch a transaction only if it belongs to the customer."""

    if not customer_id or not transaction_id:
        raise ValueError("Customer ID and Transaction ID are required")

    transactions = get_customer_transactions(customer_id, limit=100)

    for transaction in transactions:
        if transaction.get("transaction_id") == transaction_id:
            return transaction

    return None
