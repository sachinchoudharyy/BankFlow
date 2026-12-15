
from fastapi import APIRouter, Depends

from app.database.repositories.accounts import get_accounts_by_customer
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.schemas.account import AccountsListResponse

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("/", response_model=AccountsListResponse)
async def list_customer_accounts(
    identity: CustomerIdentity = Depends(get_current_customer),
):
    accounts = get_accounts_by_customer(identity.customer_id)

    return AccountsListResponse(
        success=True,
        total_accounts=len(accounts),
        accounts=accounts,
    )
