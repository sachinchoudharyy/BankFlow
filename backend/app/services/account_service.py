
from app.database.repositories.accounts import get_accounts_by_customer


def get_customer_accounts(customer_id: str) -> list[dict]:
    """
    Fetch all accounts belonging to a customer.
    Customer scoping is enforced by the repository.
    """
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    accounts = get_accounts_by_customer(customer_id)

    return accounts or []


def get_account_details(
    customer_id: str,
    account_id: str,
) -> dict | None:
    """
    Return one account only if it belongs to the customer.
    """
    if not customer_id or not account_id:
        raise ValueError("Customer ID and Account ID are required")

    accounts = get_customer_accounts(customer_id)

    for account in accounts:
        if account.get("account_id") == account_id:
            return account

    return None


def get_account_balance(
    customer_id: str,
    account_id: str,
) -> float | None:
    """
    Return the balance of a customer-owned account.
    """
    account = get_account_details(customer_id, account_id)

    if account is None:
        return None

    return float(account.get("balance", 0))
