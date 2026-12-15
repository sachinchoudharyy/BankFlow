
from unittest.mock import patch

from app.agents.service_agent import handle_cheque_book_request


CUSTOMER_ID = "CUST0001"


@patch("app.agents.service_agent.request_cheque_book")
def test_asks_for_account_id(mock_request):
    result = handle_cheque_book_request(
        CUSTOMER_ID,
        "I want a cheque book",
        [],
    )

    assert "provide the account ID" in result["agent_response"]
    mock_request.assert_not_called()


@patch("app.agents.service_agent.request_cheque_book")
def test_valid_account_requires_confirmation(mock_request):
    mock_request.return_value = {
        "status": "confirmation_required",
        "message": "Eligible",
    }

    history = [{
        "role": "assistant",
        "content": "Please provide the account ID for which you want a cheque book.",
    }]

    result = handle_cheque_book_request(
        CUSTOMER_ID,
        "ACC00001",
        history,
    )

    mock_request.assert_called_once_with(
        CUSTOMER_ID,
        "ACC00001",
        False,
    )
    assert "Reply YES" in result["agent_response"]


@patch("app.agents.service_agent.request_cheque_book")
def test_yes_submits_request(mock_request):
    mock_request.return_value = {
        "status": "success",
        "message": "Your cheque book request has been submitted.",
    }

    history = [{
        "role": "assistant",
        "content": (
            "Your account ACC00001 is eligible for a cheque book. "
            "Reply YES to submit the cheque book request."
        ),
    }]

    result = handle_cheque_book_request(
        CUSTOMER_ID,
        "YES",
        history,
    )

    mock_request.assert_called_once_with(
        CUSTOMER_ID,
        "ACC00001",
        True,
    )
    assert result["status"] == "completed"


@patch("app.agents.service_agent.request_cheque_book")
def test_no_cancels_request(mock_request):
    history = [{
        "role": "assistant",
        "content": (
            "Your account ACC00001 is eligible for a cheque book. "
            "Reply YES to submit the cheque book request."
        ),
    }]

    result = handle_cheque_book_request(
        CUSTOMER_ID,
        "NO",
        history,
    )

    mock_request.assert_not_called()
    assert "cancelled" in result["agent_response"].lower()


@patch("app.agents.service_agent.request_cheque_book")
def test_yes_without_confirmation_does_not_submit(mock_request):
    result = handle_cheque_book_request(
        CUSTOMER_ID,
        "YES",
        [],
    )

    mock_request.assert_not_called()
    assert result is None
