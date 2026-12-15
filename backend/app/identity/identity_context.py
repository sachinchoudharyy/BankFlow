from dataclasses import dataclass
from fastapi import Header, HTTPException

from app.session_store.session_manager import get_session_by_token


@dataclass(frozen=True)
class CustomerIdentity:
    customer_id: str
    session_id: str
    full_name: str


async def get_current_customer(
    authorization: str | None = Header(default=None),
) -> CustomerIdentity:

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing session credentials."
        )

    access_token = authorization.removeprefix("Bearer ").strip()

    if not access_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid session credentials."
        )

    session = get_session_by_token(access_token)

    if not session:
        raise HTTPException(
            status_code=401,
            detail="Session invalid, expired or revoked."
        )

    return CustomerIdentity(
        customer_id=session["customer_id"],
        session_id=str(session["id"]),
        full_name="",
    )