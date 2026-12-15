
from unittest.mock import Mock

import app.agents.service_agent as service_agent


def run_service_test(monkeypatch, category, query, history, records):
    card_repo = Mock(return_value=records)
    loan_repo = Mock(return_value=records)
    request_repo = Mock(return_value=records)

    monkeypatch.setattr(
        service_agent, "get_cards_by_customer", card_repo
    )
    monkeypatch.setattr(
        service_agent, "get_loans_by_customer", loan_repo
    )
    monkeypatch.setattr(
        service_agent, "get_service_requests_by_customer", request_repo
    )

    groq_mock = Mock(return_value="Verified information retrieved.")
    monkeypatch.setattr(
        service_agent.groq_provider,
        "generate_chat_response",
        groq_mock,
    )

    state = {
        "customer_id": "CUST001",
        "query": query,
        "messages": history,
    }

    result = service_agent.service_agent_node(state)

    assert result["status"] == "completed"
    assert result["agent_response"]

    if category == "cards":
        card_repo.assert_called_once_with("CUST001")
        loan_repo.assert_not_called()
        request_repo.assert_not_called()

    elif category == "loans":
        loan_repo.assert_called_once_with("CUST001")
        card_repo.assert_not_called()
        request_repo.assert_not_called()

    else:
        request_repo.assert_called_once_with("CUST001")
        card_repo.assert_not_called()
        loan_repo.assert_not_called()

    return result, groq_mock


def test_service_agent_resolves_card_followup(monkeypatch):
    result, groq_mock = run_service_test(
        monkeypatch,
        "cards",
        "What is the status of the second one?",
        [
            {"role": "user", "content": "Show my cards."},
            {
                "role": "assistant",
                "content": "You have two cards.",
            },
        ],
        [
            {
                "card_id": "CARD001",
                "card_type": "Debit",
                "network": "Visa",
                "masked_pan": "XXXX1111",
                "card_status": "Active",
            },
            {
                "card_id": "CARD002",
                "card_type": "Credit",
                "network": "Mastercard",
                "masked_pan": "XXXX2222",
                "card_status": "Blocked",
            },
        ],
    )

    assert result["status"] == "completed"
    groq_mock.assert_called_once()


def test_service_agent_resolves_loan_followup(monkeypatch):
    result, groq_mock = run_service_test(
        monkeypatch,
        "loans",
        "What is its EMI?",
        [
            {"role": "user", "content": "Show my loan details."},
            {
                "role": "assistant",
                "content": "You have one active loan.",
            },
        ],
        [
            {
                "loan_id": "LOAN001",
                "loan_type": "Personal",
                "outstanding_amount": 50000,
                "emi_amount": 4500,
                "loan_status": "Active",
            },
        ],
    )

    assert result["status"] == "completed"
    groq_mock.assert_called_once()


def test_service_agent_resolves_request_followup(monkeypatch):
    result, groq_mock = run_service_test(
        monkeypatch,
        "requests",
        "Is it completed?",
        [
            {
                "role": "user",
                "content": "Show my service requests.",
            },
            {
                "role": "assistant",
                "content": "You have one pending request.",
            },
        ],
        [
            {
                "request_id": "REQ001",
                "request_type": "Address Update",
                "request_status": "Pending",
            },
        ],
    )

    assert result["status"] == "completed"
    groq_mock.assert_called_once()


def test_service_agent_asks_clarification_for_ambiguous_query(monkeypatch):
    cards_mock = Mock()
    loans_mock = Mock()
    requests_mock = Mock()
    groq_mock = Mock()

    monkeypatch.setattr(
        service_agent, "get_cards_by_customer", cards_mock
    )
    monkeypatch.setattr(
        service_agent, "get_loans_by_customer", loans_mock
    )
    monkeypatch.setattr(
        service_agent, "get_service_requests_by_customer", requests_mock
    )
    monkeypatch.setattr(
        service_agent.groq_provider,
        "generate_chat_response",
        groq_mock,
    )

    result = service_agent.service_agent_node({
        "customer_id": "CUST001",
        "query": "What is its status?",
        "messages": [],
    })

    assert result["status"] == "completed"
    assert "clarify" in result["agent_response"].lower()

    cards_mock.assert_not_called()
    loans_mock.assert_not_called()
    requests_mock.assert_not_called()
    groq_mock.assert_not_called()
