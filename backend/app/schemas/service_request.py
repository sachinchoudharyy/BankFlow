
from pydantic import BaseModel


class ServiceRequestResponse(BaseModel):
    request_id: str
    account_id: str | None
    request_type: str
    request_status: str
    created_at: str
    details: str


class ServiceRequestsListResponse(BaseModel):
    success: bool
    total_requests: int
    requests: list[ServiceRequestResponse]
