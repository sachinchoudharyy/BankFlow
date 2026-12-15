
from pydantic import BaseModel, Field


class CustomerVerifyRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)


class CustomerVerifyResponse(BaseModel):
    success: bool
    verified: bool
    message: str
    customer_id: str | None = None
    full_name: str | None = None
