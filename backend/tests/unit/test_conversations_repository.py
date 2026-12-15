
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from app.database.repositories import conversations


class FakeQuery:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def select(self, *args, **kwargs):
        self.calls.append(("select", args, kwargs))
        return self

    def eq(self, *args, **kwargs):
        self.calls.append(("eq", args, kwargs))
        return self

    def limit(self, *args, **kwargs):
        self.calls.append(("limit", args, kwargs))
        return self

    def order(self, *args, **kwargs):
        self.calls.append(("order", args, kwargs))
        return self

    def insert(self, *args, **kwargs):
        self.calls.append(("insert", args, kwargs))
        return self

    def update(self, *args, **kwargs):
        self.calls.append(("update", args, kwargs))
        return self

    def execute(self):
        return self.responses.pop(0)


class FakeSupabase:
    def __init__(self, responses):
        self.responses = responses
        self.queries = []

    def table(self, table_name):
        query = FakeQuery(self.responses)
        query.table_name = table_name
        self.queries.append(query)
        return query


def valid_session():
    return {
        "id": "session-123",
        "expires_at": (
            datetime.now(timezone.utc) + timedelta(hours=1)
        ).isoformat(),
        "revoked_at": None,
    }


def test_verify_session_accepts_valid_session(monkeypatch):
    db = FakeSupabase([Mock(data=[valid_session()])])
    monkeypatch.setattr(conversations, "get_supabase_client", lambda: db)

    conversations._verify_session("session-123", "CUST001")


@pytest.mark.parametrize(
    "session_data",
    [
        None,
        {
            "id": "session-123",
            "expires_at": None,
            "revoked_at": "2026-12-14T10:00:00+00:00",
        },
        {
            "id": "session-123",
            "expires_at": (
                datetime.now(timezone.utc) - timedelta(hours=1)
            ).isoformat(),
            "revoked_at": None,
        },
    ],
)
def test_verify_session_rejects_invalid_sessions(
    monkeypatch, session_data
):
    data = [session_data] if session_data else []
    db = FakeSupabase([Mock(data=data)])
    monkeypatch.setattr(conversations, "get_supabase_client", lambda: db)

    with pytest.raises(ValueError):
        conversations._verify_session("session-123", "CUST001")


def test_get_conversation_history_returns_chronological_messages(
    monkeypatch,
):
    messages = [
        {"role": "assistant", "content": "Hello", "created_at": "2026-12-15T10:01:00Z"},
        {"role": "user", "content": "Hi", "created_at": "2026-12-15T10:00:00Z"},
    ]

    db = FakeSupabase([
        Mock(data=[valid_session()]),
        Mock(data=messages),
    ])
    monkeypatch.setattr(conversations, "get_supabase_client", lambda: db)

    result = conversations.get_conversation_history(
        "session-123", "CUST001"
    )

    assert result == list(reversed(messages))
    assert db.queries[1].table_name == "chat_messages"


@pytest.mark.parametrize("limit", [0, 101, -1])
def test_get_conversation_history_rejects_invalid_limit(limit):
    with pytest.raises(ValueError, match="History limit"):
        conversations.get_conversation_history(
            "session-123", "CUST001", limit=limit
        )


def test_save_message_inserts_and_returns_message(monkeypatch):
    saved_message = {
        "id": "message-123",
        "session_id": "session-123",
        "role": "user",
        "content": "Show my balance",
    }

    db = FakeSupabase([
        Mock(data=[valid_session()]),
        Mock(data=[saved_message]),
        Mock(data=[]),
    ])
    monkeypatch.setattr(conversations, "get_supabase_client", lambda: db)

    result = conversations.save_message(
        "session-123",
        "CUST001",
        "user",
        "  Show my balance  ",
    )

    assert result == saved_message
    assert db.queries[1].table_name == "chat_messages"
    assert db.queries[2].table_name == "chat_sessions"
    assert db.queries[1].calls[0][1][0] == {
        "session_id": "session-123",
        "role": "user",
        "content": "Show my balance",
    }


@pytest.mark.parametrize(
    "role,content",
    [
        ("system", "Invalid role"),
        ("user", ""),
        ("assistant", "   "),
    ],
)
def test_save_message_rejects_invalid_input(role, content):
    with pytest.raises(ValueError):
        conversations.save_message(
            "session-123", "CUST001", role, content
        )
