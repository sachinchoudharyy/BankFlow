
from datetime import datetime, timezone

from app.database.supabase_client import get_supabase_client


def get_conversation_history(
    session_id: str,
    customer_id: str,
    limit: int = 20,
) -> list[dict]:
    supabase = get_supabase_client()

    # Verify session belongs to the customer
    session = (
        supabase.table("chat_sessions")
        .select("id")
        .eq("id", session_id)
        .eq("customer_id", customer_id)
        .is_("revoked_at", "null")
        .limit(1)
        .execute()
    )

    if not session.data:
        raise ValueError("Invalid conversation session.")

    response = (
        supabase.table("chat_messages")
        .select("role, content, created_at")
        .eq("session_id", session_id)
        .order("created_at", desc=True)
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

    supabase = get_supabase_client()

    # Verify session ownership
    session = (
        supabase.table("chat_sessions")
        .select("id")
        .eq("id", session_id)
        .eq("customer_id", customer_id)
        .is_("revoked_at", "null")
        .limit(1)
        .execute()
    )

    if not session.data:
        raise ValueError("Invalid conversation session.")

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

    return response.data[0]
