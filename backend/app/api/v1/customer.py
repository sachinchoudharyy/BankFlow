
from fastapi import APIRouter

from app.identity.customer_verification import verify_customer
from app.schemas.customer import (
    CustomerVerifyRequest,
    CustomerVerifyResponse,
)

router = APIRouter(prefix="/customer", tags=["Customer"])


@router.post("/verify", response_model=CustomerVerifyResponse)
async def customer_verification(payload: CustomerVerifyRequest):
    customer = verify_customer(
        payload.customer_id,
        payload.full_name,
    )

    if not customer:
        return CustomerVerifyResponse(
            success=True,
            verified=False,
            message="Customer verification failed.",
        )

    return CustomerVerifyResponse(
        success=True,
        verified=True,
        message="Customer verified successfully.",
        customer_id=customer["customer_id"],
        full_name=customer["full_name"],
    )
