
from fastapi import APIRouter, Depends, Query

from app.database.repositories.transactions import (
    get_transactions_by_customer,
)
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.schemas.transaction import TransactionsListResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("/", response_model=TransactionsListResponse)
async def list_customer_transactions(
    limit: int = Query(default=20, ge=1, le=100),
    identity: CustomerIdentity = Depends(get_current_customer),
):
    transactions = get_transactions_by_customer(
        identity.customer_id,
        limit,
    )

    return TransactionsListResponse(
        success=True,
        total_transactions=len(transactions),
        transactions=transactions,
    )
