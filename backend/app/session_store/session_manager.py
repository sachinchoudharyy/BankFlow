
import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from app.database.supabase_client import get_supabase_client

SESSION_DURATION_HOURS = 24


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_customer_session(customer_id: str):
    access_token = secrets.token_urlsafe(32)
    token_hash = hash_token(access_token)

    expires_at = datetime.now(UTC) + timedelta(
        hours=SESSION_DURATION_HOURS
    )

    response = (
        get_supabase_client()
        .table("chat_sessions")
        .insert({
            "customer_id": customer_id,
            "title": "New Conversation",
            "token_hash": token_hash,
            "expires_at": expires_at.isoformat(),
        })
        .execute()
    )

    session = response.data[0]

    return {
        "id": session["id"],
        "customer_id": session["customer_id"],
        "title": session["title"],
        "access_token": access_token,
        "expires_at": expires_at,
    }


def get_session_by_token(access_token: str):
    token_hash = hash_token(access_token)

    response = (
        get_supabase_client()
        .table("chat_sessions")
        .select("id, customer_id, title, expires_at, revoked_at")
        .eq("token_hash", token_hash)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    session = response.data[0]

    if session["revoked_at"] is not None:
        return None

    expires_at = datetime.fromisoformat(
        session["expires_at"].replace("Z", "+00:00")
    )

    if expires_at <= datetime.now(UTC):
        return None

    return session


def revoke_session_by_token(access_token: str) -> bool:
    token_hash = hash_token(access_token)

    response = (
        get_supabase_client()
        .table("chat_sessions")
        .update({"revoked_at": datetime.now(UTC).isoformat()})
        .eq("token_hash", token_hash)
        .is_("revoked_at", "null")
        .execute()
    )

    return bool(response.data)
