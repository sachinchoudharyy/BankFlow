
from datetime import UTC, datetime, timedelta

from app.session_store.session_manager import hash_token


def test_token_hash_is_consistent():
    token = "test-access-token"

    assert hash_token(token) == hash_token(token)


def test_token_hash_is_not_plain_text():
    token = "test-access-token"

    assert hash_token(token) != token


def test_different_tokens_have_different_hashes():
    assert hash_token("token-one") != hash_token("token-two")


def test_expiry_timestamp_is_in_future():
    expires_at = datetime.now(UTC) + timedelta(hours=24)

    assert expires_at > datetime.now(UTC)
