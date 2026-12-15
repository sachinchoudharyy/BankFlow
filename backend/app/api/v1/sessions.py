
from fastapi import APIRouter, Header, HTTPException

from app.identity.customer_verification import verify_customer
from app.schemas.chat import CreateSessionRequest, SessionResponse
from app.session_store.session_manager import (
    create_customer_session,
    revoke_session_by_token,
)

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post("/", response_model=SessionResponse)
async def create_session(payload: CreateSessionRequest):
    customer = verify_customer(
        payload.customer_id,
        payload.full_name,
    )

    if not customer:
        raise HTTPException(
            status_code=401,
            detail="Customer verification failed.",
        )

    session = create_customer_session(customer["customer_id"])

    return SessionResponse(
        success=True,
        session_id=session["id"],
        customer_id=session["customer_id"],
        access_token=session["access_token"],
        expires_at=session["expires_at"],
        title=session["title"],
    )


@router.post("/logout")
async def logout_customer(
    authorization: str | None = Header(default=None),
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing session credentials.",
        )

    access_token = authorization.removeprefix("Bearer ").strip()

    if not access_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid session credentials.",
        )

    revoked = revoke_session_by_token(access_token)

    if not revoked:
        raise HTTPException(
            status_code=401,
            detail="Session invalid or already revoked.",
        )

    return {
        "success": True,
        "message": "Logged out successfully.",
    }
