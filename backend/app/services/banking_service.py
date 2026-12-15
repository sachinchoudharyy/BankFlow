
from app.database.repositories.cards import get_cards_by_customer
from app.database.repositories.loans import get_loans_by_customer
from app.database.repositories.service_requests import (
    create_service_request,
    get_service_requests_by_customer,
)
from app.services.account_service import get_account_details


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



def request_cheque_book(
    customer_id: str,
    account_id: str,
    confirmed: bool,
) -> dict:
    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required")

    if not account_id or not account_id.strip():
        raise ValueError("Account ID is required")

    # Verify ownership before asking for confirmation.
    account = get_account_details(customer_id, account_id)

    if account is None:
        return {"status": "error", "message": "Account not found."}

    if account.get("account_status") != "active":
        return {
            "status": "error",
            "message": "Cheque book requests require an active account.",
        }

    # No database write before explicit confirmation.
    if not confirmed:
        return {
            "status": "confirmation_required",
            "account_id": account_id,
            "account_type": account.get("account_type"),
            "message": (
                f"Your {account.get('account_type')} account "
                f"{account_id} is eligible. "
                "Please confirm if you want to submit the cheque book request."
            ),
        }

    request = create_service_request(
        customer_id=customer_id,
        account_id=account_id,
        request_type="Cheque Book",
        details="Cheque book request submitted by customer.",
    )

    if not request:
        return {
            "status": "error",
            "message": "Request could not be created.",
        }

    return {
        "status": "success",
        "message": "Your cheque book request has been submitted.",
        "request": request,
    }
