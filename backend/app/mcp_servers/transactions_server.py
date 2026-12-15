
from mcp.server.fastmcp import FastMCP

from app.services.transaction_service import (
    get_customer_transactions,
    get_transaction_details,
)
from app.services.statement_service import generate_statement

mcp = FastMCP("BankFlow Transactions Server")


@mcp.tool()
def get_customer_transactions_tool(
    customer_id: str,
    limit: int = 20,
) -> list[dict]:
    """Get recent transactions belonging to a customer."""
    return get_customer_transactions(customer_id, limit)


@mcp.tool()
def get_transaction_details_tool(
    customer_id: str,
    transaction_id: str,
) -> dict:
    """Get details of a specific customer-owned transaction."""
    transaction = get_transaction_details(customer_id, transaction_id)

    if transaction is None:
        return {"error": "Transaction not found"}

    return transaction


@mcp.tool()
def generate_statement_tool(
    customer_id: str,
    account_id: str,
    limit: int = 100,
) -> dict:
    """Generate a transaction statement summary for a customer-owned account."""
    return generate_statement(customer_id, account_id, limit)


if __name__ == "__main__":
    mcp.run(transport="stdio")
