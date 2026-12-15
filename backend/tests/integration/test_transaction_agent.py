from app.agents.transaction_agent import transaction_agent_node


def test_transaction_agent_returns_customer_transactions():
    state = {
        "customer_id": "CUST001",
        "query": "Show my recent transactions",
    }

    result = transaction_agent_node(state)

    assert result["status"] == "completed"
    assert isinstance(result["agent_response"], str)
    assert len(result["agent_response"]) > 0


def test_transaction_agent_uses_conversation_history():
    state = {
        "customer_id": "CUST001",
        "session_id": "integration-test",
        "query": "What about the previous transaction?",
        "messages": [
            {
                "role": "user",
                "content": "Show my recent transactions.",
            },
            {
                "role": "assistant",
                "content": "Your latest transaction was at Amazon.",
            },
        ],
    }

    result = transaction_agent_node(state)

    assert result["status"] == "completed"
    assert isinstance(result["agent_response"], str)
    assert len(result["agent_response"]) > 0
