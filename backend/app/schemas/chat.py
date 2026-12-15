
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    customer_id: str
    full_name: str


class SessionResponse(BaseModel):
    success: bool
    session_id: UUID
    customer_id: str
    access_token: str
    expires_at: datetime
    title: str | None = None

class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    success: bool
    response: str
    intent: str
    status: str