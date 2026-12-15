
from app.agents.accounts_agent import accounts_agent_node


def test_accounts_agent_returns_customer_accounts():
    state = {
        "customer_id": "CUST0001",
        "session_id": "integration-test",
        "query": "Show my account balance",
        "messages": [],
    }

    result = accounts_agent_node(state)

    assert result["status"] == "completed"
    assert isinstance(result["agent_response"], str)
    assert len(result["agent_response"]) > 0


def test_accounts_agent_uses_conversation_history():
    state = {
        "customer_id": "CUST0001",
        "session_id": "integration-test",
        "query": "What about my second account?",
        "messages": [
            {
                "role": "user",
                "content": "Show my bank accounts.",
            },
            {
                "role": "assistant",
                "content": "You have two accounts: ACC001 and ACC002.",
            },
        ],
    }

    result = accounts_agent_node(state)

    assert result["status"] == "completed"
    assert isinstance(result["agent_response"], str)
    assert len(result["agent_response"]) > 0
