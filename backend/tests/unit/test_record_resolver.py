
import pytest

from app.agents.record_resolver import resolve_record


CARDS = [
    {"card_id": "CARD001", "card_status": "active"},
    {"card_id": "CARD002", "card_status": "blocked"},
    {"card_id": "CARD003", "card_status": "active"},
]

LOANS = [
    {"loan_id": "LOAN001", "loan_status": "active"},
    {"loan_id": "LOAN002", "loan_status": "closed"},
]

REQUESTS = [
    {"request_id": "REQ001", "request_status": "pending"},
    {"request_id": "REQ002", "request_status": "completed"},
]


def test_select_second_card():
    result = resolve_record("cards", CARDS, "Show my second card")
    assert result["status"] == "selected"
    assert result["record"]["card_id"] == "CARD002"


def test_select_first_loan():
    result = resolve_record("loans", LOANS, "Show my first loan")
    assert result["status"] == "selected"
    assert result["record"]["loan_id"] == "LOAN001"


def test_filter_pending_request():
    result = resolve_record("requests", REQUESTS, "Show my pending request")
    assert result["status"] == "selected"
    assert result["record"]["request_id"] == "REQ001"


def test_filter_status_then_select_ordinal():
    result = resolve_record("cards", CARDS, "Show my second active card")
    assert result["status"] == "selected"
    assert result["record"]["card_id"] == "CARD003"


def test_select_by_exact_id():
    result = resolve_record("cards", CARDS, "Show CARD002")
    assert result["status"] == "selected"
    assert result["record"]["card_id"] == "CARD002"


def test_missing_ordinal_returns_not_found():
    result = resolve_record("loans", LOANS, "Show my fifth loan")
    assert result["status"] == "not_found"


def test_multiple_matching_records_are_ambiguous():
    result = resolve_record("cards", CARDS, "Show my card")
    assert result["status"] == "ambiguous"
    assert result["record"] is None


def test_no_matching_status_returns_not_found():
    result = resolve_record("cards", CARDS, "Show my pending card")
    assert result["status"] == "not_found"


def test_empty_records_returns_not_found():
    result = resolve_record("cards", [], "Show my first card")
    assert result["status"] == "not_found"


def test_conflicting_statuses_are_ambiguous():
    result = resolve_record("cards", CARDS, "Show my active and blocked cards")
    assert result["status"] == "ambiguous"


def test_invalid_category_returns_invalid():
    result = resolve_record("accounts", CARDS, "Show my first account")
    assert result["status"] == "invalid"


def test_ambiguous_ordinal_references_do_not_guess():
    result = resolve_record("cards", CARDS, "Show my first and second card")
    assert result["status"] == "ambiguous"
