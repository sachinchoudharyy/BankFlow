from app.agents.service_agent import service_agent_node


def test_service_agent_returns_loan_information():
    state = {
        "customer_id": "CUST001",
        "query": "Show my loan details",
    }

    result = service_agent_node(state)

    assert result["status"] == "completed"
    assert isinstance(result["agent_response"], str)
    assert len(result["agent_response"]) > 0