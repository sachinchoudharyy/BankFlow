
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



def test_groq_coordinator_understands_followup_context():
    state = {
        "customer_id": "CUST001",
        "session_id": "integration-test",
        "messages": [
            {
                "role": "user",
                "content": "Show my cards.",
            },
            {
                "role": "assistant",
                "content": "You have two cards: a debit card and a credit card.",
            },
        ],
        "query": "What is the status of the second one?",
    }

    result = coordinator_node(state)

    print("\nFollow-up query:", state["query"])
    print("Result:", result)

    assert result["status"] == "routed"
    assert result["intent"] == "services"
