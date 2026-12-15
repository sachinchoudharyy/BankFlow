
from fastapi.testclient import TestClient

from app.main import app
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.api.v1 import chat as chat_module


def test_chat_api_preserves_history_between_requests(monkeypatch):
    customer = CustomerIdentity(
        customer_id="CUST001",
        session_id="test-session",
        full_name="Test Customer",
    )

    app.dependency_overrides[get_current_customer] = lambda: customer

    conversation = []
    captured_states = []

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
            captured_states.append(state.copy())

            return {
                "agent_response": f"Mock response {len(captured_states)}",
                "intent": "accounts",
                "status": "completed",
            }

    monkeypatch.setattr(
        chat_module, "load_conversation", fake_load_conversation
    )
    monkeypatch.setattr(
        chat_module, "add_user_message", fake_add_user_message
    )
    monkeypatch.setattr(
        chat_module, "add_assistant_message", fake_add_assistant_message
    )
    monkeypatch.setattr(
        chat_module, "bankflow_graph", FakeGraph()
    )

    try:
        with TestClient(app) as client:
            first = client.post(
                "/api/v1/chat/",
                json={"query": "Show my account balance"},
            )

            assert first.status_code == 200
            assert len(captured_states) == 1
            assert captured_states[0]["messages"] == []

            second = client.post(
                "/api/v1/chat/",
                json={"query": "What about my second account?"},
            )

            assert second.status_code == 200
            assert len(captured_states) == 2

            assert captured_states[1]["messages"] == [
                {
                    "role": "user",
                    "content": "Show my account balance",
                },
                {
                    "role": "assistant",
                    "content": "Mock response 1",
                },
            ]

            assert len(conversation) == 4

    finally:
        app.dependency_overrides.pop(get_current_customer, None)
