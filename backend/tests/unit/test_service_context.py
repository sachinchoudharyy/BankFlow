
import pytest

from app.agents.service_context import resolve_service_category


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("Show my cards", "cards"),
        ("Check my debit card", "cards"),
        ("What is my loan EMI?", "loans"),
        ("Show my loan details", "loans"),
        ("Check my KYC request", "requests"),
        ("Update my address", "requests"),
        ("What is its status?", "ambiguous"),
    ],
)
def test_explicit_service_category(query, expected):
    assert resolve_service_category(query) == expected


def test_resolves_card_followup():
    messages = [
        {"role": "user", "content": "Show my cards."},
        {"role": "assistant", "content": "You have two cards."},
    ]

    assert (
        resolve_service_category(
            "What is the status of the second one?",
            messages,
        )
        == "cards"
    )


def test_resolves_loan_followup():
    messages = [
        {"role": "user", "content": "Show my loan details."},
    ]

    assert resolve_service_category("What is its EMI?", messages) == "loans"


def test_resolves_request_followup():
    messages = [
        {"role": "user", "content": "Show my service requests."},
    ]

    assert resolve_service_category("Is it completed?", messages) == "requests"


def test_ambiguous_without_history():
    assert resolve_service_category("What about the second one?") == "ambiguous"



def test_multiple_categories_in_history_are_ambiguous():
    messages = [
        {"role": "user", "content": "Show my cards and loans."}
    ]

    assert resolve_service_category("What is its status?", messages) == "ambiguous"


def test_loan_and_request_context_is_ambiguous():
    messages = [
        {"role": "user", "content": "Show my loan and KYC request."}
    ]

    assert resolve_service_category("What is its status?", messages) == "ambiguous"


def test_explicit_category_overrides_mixed_history():
    messages = [
        {"role": "user", "content": "Show my cards and loans."}
    ]

    assert resolve_service_category("Show my cards", messages) == "cards"


def test_single_category_followup_still_works():
    messages = [
        {"role": "user", "content": "Show my debit card."}
    ]

    assert resolve_service_category("What is its status?", messages) == "cards"
