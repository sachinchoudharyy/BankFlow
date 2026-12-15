
from mcp.server.fastmcp import FastMCP

from app.services.banking_service import (
    get_customer_service_requests,
    request_cheque_book,
)
from app.services.card_service import (
    get_customer_cards,
    get_card_details,
)
from app.services.loan_service import (
    get_customer_loans,
    get_loan_details,
)

mcp = FastMCP("BankFlow Services Server")


@mcp.tool()
def get_customer_cards_tool(customer_id: str) -> list[dict]:
    """Get all cards belonging to a customer."""
    return get_customer_cards(customer_id)


@mcp.tool()
def get_card_details_tool(customer_id: str, card_id: str) -> dict:
    """Get details of a specific customer-owned card."""
    card = get_card_details(customer_id, card_id)

    if card is None:
        return {"error": "Card not found"}

    return card


@mcp.tool()
def get_customer_loans_tool(customer_id: str) -> list[dict]:
    """Get all loans belonging to a customer."""
    return get_customer_loans(customer_id)


@mcp.tool()
def get_loan_details_tool(customer_id: str, loan_id: str) -> dict:
    """Get details of a specific customer-owned loan."""
    loan = get_loan_details(customer_id, loan_id)

    if loan is None:
        return {"error": "Loan not found"}

    return loan


@mcp.tool()
def get_customer_service_requests_tool(customer_id: str) -> list[dict]:
    """Get service requests belonging to a customer."""
    return get_customer_service_requests(customer_id)

@mcp.tool()
def request_cheque_book_tool(
    customer_id: str,
    account_id: str,
    confirmed: bool,
) -> dict:
    """Submit a cheque book request after explicit customer confirmation."""
    return request_cheque_book(
        customer_id=customer_id,
        account_id=account_id,
        confirmed=confirmed,
    )

if __name__ == "__main__":
    mcp.run(transport="stdio")
