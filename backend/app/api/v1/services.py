
from fastapi import APIRouter, Depends

from app.database.repositories.service_requests import (
    get_service_requests_by_customer,
)
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.schemas.service_request import ServiceRequestsListResponse

router = APIRouter(prefix="/services", tags=["Services"])


@router.get("/", response_model=ServiceRequestsListResponse)
async def list_customer_service_requests(
    identity: CustomerIdentity = Depends(get_current_customer),
):
    requests = get_service_requests_by_customer(identity.customer_id)

    return ServiceRequestsListResponse(
        success=True,
        total_requests=len(requests),
        requests=requests,
    )
