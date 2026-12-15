
from fastapi.testclient import TestClient

from app.main import app
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.api.v1 import chat as chat_module
from app.agents import service_agent


def test_cheque_book_confirmation_through_chat(monkeypatch):
    customer = CustomerIdentity(
        customer_id="CUST0001",
        session_id="cheque-chat-test",
        full_name="Test Customer",
    )

    app.dependency_overrides[get_current_customer] = lambda: customer

    conversation = []
    tool_calls = []

    def fake_load_conversation(session_id, customer_id):
        return list(conversation)

    def fake_add_user_message(session_id, customer_id, content):
        conversation.append({
            "role": "user",
            "content": content,
        })

    def fake_add_assistant_message(session_id, customer_id, content):
        conversation.append({
            "role": "assistant",
            "content": content,
        })

    class FakeGraph:
        def invoke(self, state):
            return service_agent.service_agent_node(state)

    def fake_request_cheque_book(customer_id, account_id, confirmed):
        tool_calls.append((customer_id, account_id, confirmed))

        if not confirmed:
            return {
                "status": "confirmation_required",
                "message": "Account eligible.",
            }

        return {
            "status": "success",
            "message": "Your cheque book request has been submitted.",
        }

    monkeypatch.setattr(chat_module, "load_conversation", fake_load_conversation)
    monkeypatch.setattr(chat_module, "add_user_message", fake_add_user_message)
    monkeypatch.setattr(chat_module, "add_assistant_message", fake_add_assistant_message)
    monkeypatch.setattr(chat_module, "bankflow_graph", FakeGraph())
    monkeypatch.setattr(
        service_agent,
        "request_cheque_book",
        fake_request_cheque_book,
    )

    try:
        with TestClient(app) as client:
            first = client.post(
                "/api/v1/chat/",
                json={"query": "I want a cheque book"},
            )

            assert first.status_code == 200
            assert "account ID" in first.json()["response"]

            second = client.post(
                "/api/v1/chat/",
                json={"query": "ACC00001"},
            )

            assert second.status_code == 200
            assert "Reply YES" in second.json()["response"]

            assert tool_calls == [
                ("CUST0001", "ACC00001", False)
            ]

            third = client.post(
                "/api/v1/chat/",
                json={"query": "YES"},
            )

            assert third.status_code == 200
            assert "submitted" in third.json()["response"].lower()

            assert tool_calls == [
                ("CUST0001", "ACC00001", False),
                ("CUST0001", "ACC00001", True),
            ]

    finally:
        app.dependency_overrides.pop(get_current_customer, None)
