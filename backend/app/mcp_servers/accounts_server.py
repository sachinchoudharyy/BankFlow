
from mcp.server.fastmcp import FastMCP

from app.services.account_service import (
    get_customer_accounts,
    get_account_details,
    get_account_balance,
)

mcp = FastMCP("BankFlow Accounts Server")


@mcp.tool()
def get_customer_accounts_tool(customer_id: str) -> list[dict]:
    """Get all bank accounts belonging to a customer."""
    return get_customer_accounts(customer_id)


@mcp.tool()
def get_account_details_tool(
    customer_id: str,
    account_id: str,
) -> dict:
    """Get details of a specific customer-owned account."""
    account = get_account_details(customer_id, account_id)

    if account is None:
        return {"error": "Account not found"}

    return account


@mcp.tool()
def get_account_balance_tool(
    customer_id: str,
    account_id: str,
) -> dict:
    """Get the balance of a specific customer-owned account."""
    balance = get_account_balance(customer_id, account_id)

    if balance is None:
        return {"error": "Account not found"}

    return {
        "account_id": account_id,
        "balance": balance,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
