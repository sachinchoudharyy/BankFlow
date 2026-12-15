
from datetime import datetime, timezone

from app.database.supabase_client import get_supabase_client



def _verify_session(session_id: str, customer_id: str) -> None:
    supabase = get_supabase_client()

    session = (
        supabase.table("chat_sessions")
        .select("id, expires_at, revoked_at")
        .eq("id", session_id)
        .eq("customer_id", customer_id)
        .limit(1)
        .execute()
    )

    if not session.data:
        raise ValueError("Invalid conversation session.")

    session_data = session.data[0]

    if session_data["revoked_at"] is not None:
        raise ValueError("Conversation session has been revoked.")

    expires_at = session_data["expires_at"]

    if expires_at:
        expiry = datetime.fromisoformat(
            expires_at.replace("Z", "+00:00")
        )

        if expiry <= datetime.now(timezone.utc):
            raise ValueError("Conversation session has expired.")




def get_conversation_history(
    session_id: str,
    customer_id: str,
    limit: int = 20,
) -> list[dict]:
    if not 1 <= limit <= 100:
        raise ValueError("History limit must be between 1 and 100.")

    # Verify session ownership, expiry and revocation
    _verify_session(session_id, customer_id)

    supabase = get_supabase_client()

    response = (
        supabase.table("chat_messages")
        .select("role, content, created_at")
        .eq("session_id", session_id)
        .order("created_at", desc=True)
        .order("id", desc=True)
        .limit(limit)
        .execute()
    )

    # Return messages in chronological order
    return list(reversed(response.data or []))



def save_message(
    session_id: str,
    customer_id: str,
    role: str,
    content: str,
) -> dict:
    if role not in {"user", "assistant"}:
        raise ValueError("Invalid message role.")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty.")

    # Verify session ownership, expiry and revocation
    _verify_session(session_id, customer_id)

    supabase = get_supabase_client()

    response = (
        supabase.table("chat_messages")
        .insert({
            "session_id": session_id,
            "role": role,
            "content": content.strip(),
        })
        .execute()
    )

    # Update session activity
    supabase.table("chat_sessions").update({
        "updated_at": datetime.now(timezone.utc).isoformat()
    }).eq("id", session_id).execute()

    if not response.data:
        raise RuntimeError("Failed to save conversation message.")

    return response.data[0]
