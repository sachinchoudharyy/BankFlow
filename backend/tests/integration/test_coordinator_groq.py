
import pytest

from app.graph.nodes import coordinator_node


@pytest.mark.parametrize(
    ("query", "expected_intent"),
    [
        ("What is my account balance?", "accounts"),
        ("Show my recent transactions", "transactions"),
        ("What is my loan EMI?", "services"),
        ("Hello, how are you?", "general"),
    ],
)
def test_groq_coordinator_classification(query, expected_intent):
    state = {
        "customer_id": "CUST001",
        "session_id": "integration-test",
        "query": query,
    }

    result = coordinator_node(state)

    print(f"\nQuery: {query}")
    print(f"Result: {result}")

    assert result["status"] == "routed"
    assert result["intent"] == expected_intent
