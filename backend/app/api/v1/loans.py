
from fastapi import APIRouter, Depends

from app.database.repositories.loans import get_loans_by_customer
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.schemas.loan import LoansListResponse

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.get("/", response_model=LoansListResponse)
async def list_customer_loans(
    identity: CustomerIdentity = Depends(get_current_customer),
):
    loans = get_loans_by_customer(identity.customer_id)

    return LoansListResponse(
        success=True,
        total_loans=len(loans),
        loans=loans,
    )
