
from app.services.transaction_service import get_customer_transactions


def generate_statement(
    customer_id: str,
    account_id: str,
    limit: int = 100,
) -> dict:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    if not account_id or not account_id.strip():
        raise ValueError("Account ID is required")

    transactions = get_customer_transactions(customer_id, limit)

    account_transactions = [
        transaction
        for transaction in transactions
        if transaction.get("account_id") == account_id
    ]

    total_credits = sum(
        float(t.get("amount", 0))
        for t in account_transactions
        if str(t.get("transaction_type", "")).lower() == "credit"
    )

    total_debits = sum(
        float(t.get("amount", 0))
        for t in account_transactions
        if str(t.get("transaction_type", "")).lower() == "debit"
    )

    return {
        "account_id": account_id,
        "transaction_count": len(account_transactions),
        "total_credits": round(total_credits, 2),
        "total_debits": round(total_debits, 2),
        "transactions": account_transactions,
    }
