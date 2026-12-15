
from app.database.repositories.loans import get_loans_by_customer


def get_customer_loans(customer_id: str) -> list[dict]:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    return get_loans_by_customer(customer_id) or []


def get_loan_details(customer_id: str, loan_id: str) -> dict | None:
    if not customer_id or not loan_id:
        raise ValueError("Customer ID and Loan ID are required")

    loans = get_customer_loans(customer_id)

    for loan in loans:
        if loan.get("loan_id") == loan_id:
            return loan

    return None
