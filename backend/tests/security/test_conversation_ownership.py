
import importlib
from unittest.mock import Mock

import pytest


conversation_repo = importlib.import_module(
    "app.database.repositories.conversations"
)


class FakeQuery:
    def __init__(self, table_name):
        self.table_name = table_name
        self.filters = []

    def select(self, *args):
        return self

    def eq(self, column, value):
        self.filters.append((column, value))
        return self

    def limit(self, value):
        return self

    def execute(self):
        # Simulate: session does not belong to this customer.
        return Mock(data=[])


class FakeSupabase:
    def __init__(self):
        self.tables_called = []

    def table(self, table_name):
        self.tables_called.append(table_name)
        return FakeQuery(table_name)


def test_customer_cannot_read_another_customers_conversation(
    monkeypatch,
):
    fake_supabase = FakeSupabase()

    monkeypatch.setattr(
        conversation_repo,
        "get_supabase_client",
        lambda: fake_supabase,
    )

    with pytest.raises(ValueError, match="Invalid conversation session"):
        conversation_repo.get_conversation_history(
            session_id="customer_a_session",
            customer_id="CUST0002",
        )

    assert fake_supabase.tables_called == ["chat_sessions"]


def test_customer_cannot_write_to_another_customers_conversation(
    monkeypatch,
):
    fake_supabase = FakeSupabase()

    monkeypatch.setattr(
        conversation_repo,
        "get_supabase_client",
        lambda: fake_supabase,
    )

    with pytest.raises(ValueError, match="Invalid conversation session"):
        conversation_repo.save_message(
            session_id="customer_a_session",
            customer_id="CUST0002",
            role="user",
            content="Show my balance",
        )

    # No message insert or update should happen.
    assert fake_supabase.tables_called == ["chat_sessions"]
