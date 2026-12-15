
from unittest.mock import patch

from app.graph.workflow import bankflow_graph
from app.graph.routing import initial_state


def run_query(query: str, intent: str | None = None):
    state = initial_state(
        customer_id="CUST001",
        session_id="test-session",
        query=query,
    )

    if intent is None:
        return bankflow_graph.invoke(state)

    with patch(
        "app.graph.nodes.groq_provider.generate_chat_response",
        return_value=f'{{"intent": "{intent}"}}',
    ):
        return bankflow_graph.invoke(state)


def test_accounts_routing():
    result = run_query("What is my account balance?", "accounts")
    assert result["intent"] == "accounts"
    assert result["status"] == "completed"


def test_transactions_routing():
    result = run_query("Show my recent transactions", "transactions")
    assert result["intent"] == "transactions"
    assert result["status"] == "completed"


def test_services_routing():
    result = run_query("What is my loan EMI?", "services")
    assert result["intent"] == "services"
    assert result["status"] == "completed"


def test_general_routing():
    result = run_query("Hello, how are you?", "general")
    assert result["intent"] == "general"
    assert "I can help you" in result["agent_response"]



def test_invalid_json_stops_workflow():
    with patch(
        "app.graph.nodes.groq_provider.generate_chat_response",
        return_value="This is not JSON",
    ):
        result = run_query("Show my balance")

    assert result["status"] == "error"
    assert "unable to process" in result["agent_response"].lower()


def test_invalid_intent_stops_workflow():
    with patch(
        "app.graph.nodes.groq_provider.generate_chat_response",
        return_value='{"intent": "payments"}',
    ):
        result = run_query("Show my balance")

    assert result["status"] == "error"


def test_groq_api_failure_stops_workflow():
    with patch(
        "app.graph.nodes.groq_provider.generate_chat_response",
        side_effect=RuntimeError("API unavailable"),
    ):
        result = run_query("Show my balance")

    assert result["status"] == "error"
