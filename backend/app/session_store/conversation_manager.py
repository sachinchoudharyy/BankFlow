
from app.database.repositories.conversations import (
    get_conversation_history,
    save_message,
)


def load_conversation(
    session_id: str,
    customer_id: str,
    limit: int = 20,
) -> list[dict]:
    return get_conversation_history(
        session_id=session_id,
        customer_id=customer_id,
        limit=limit,
    )


def add_user_message(
    session_id: str,
    customer_id: str,
    content: str,
) -> dict:
    return save_message(
        session_id=session_id,
        customer_id=customer_id,
        role="user",
        content=content,
    )


def add_assistant_message(
    session_id: str,
    customer_id: str,
    content: str,
) -> dict:
    return save_message(
        session_id=session_id,
        customer_id=customer_id,
        role="assistant",
        content=content,
    )
