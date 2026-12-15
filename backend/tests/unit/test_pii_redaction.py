
from app.security.pii_redaction import redact_pii


def test_redacts_email():
    result = redact_pii("Email: sachin@example.com")
    assert "[REDACTED_EMAIL]" in result
    assert "sachin@example.com" not in result


def test_redacts_pan():
    result = redact_pii("PAN: ABCDE1234F")
    assert "[REDACTED_PAN]" in result
    assert "ABCDE1234F" not in result


def test_redacts_aadhaar():
    result = redact_pii("Aadhaar: 1234 5678 9012")
    assert "[REDACTED_AADHAAR]" in result
    assert "1234 5678 9012" not in result


def test_redacts_phone():
    result = redact_pii("Phone: 9876543210")
    assert "[REDACTED_PHONE]" in result
    assert "9876543210" not in result


def test_redacts_card_number():
    result = redact_pii("Card: 1234567890123456")
    assert "[REDACTED_CARD]" in result
    assert "1234567890123456" not in result


def test_redacts_ifsc():
    result = redact_pii("IFSC: HDFC0001234")
    assert "[REDACTED_IFSC]" in result
    assert "HDFC0001234" not in result


def test_redacts_multiple_pii_values():
    result = redact_pii(
        "Email sachin@example.com and phone 9876543210"
    )
    assert "[REDACTED_EMAIL]" in result
    assert "[REDACTED_PHONE]" in result


def test_preserves_normal_banking_data():
    text = "Account ACC00001 has balance INR 349,967.88"
    assert redact_pii(text) == text


def test_preserves_synthetic_customer_id():
    text = "Customer ID: CUST0001"
    assert redact_pii(text) == text


def test_handles_empty_and_non_string_values():
    assert redact_pii("") == ""
    assert redact_pii(None) is None
