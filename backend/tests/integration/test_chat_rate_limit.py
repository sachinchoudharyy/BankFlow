from fastapi.testclient import TestClient

from app.main import app
from app.identity.identity_context import get_current_customer
from app.security.rate_limiter import chat_rate_limiter
from app.identity.identity_context import CustomerIdentity


def test_chat_rate_limit_blocks_21st_request(monkeypatch):
    chat_rate_limiter.requests.clear()

    app.dependency_overrides[get_current_customer] = lambda: CustomerIdentity(
        customer_id="CUST0001",
        session_id="rate-limit-test-session",
        full_name="Test User",
    )

    try:
        client = TestClient(app)

        for _ in range(20):
            response = client.post(
                "/api/v1/chat/",
                json={"query": "Show my accounts"},
            )
            assert response.status_code != 429

        response = client.post(
            "/api/v1/chat/",
            json={"query": "Show my accounts"},
        )

        assert response.status_code == 429
        assert "Retry-After" in response.headers

    finally:
        app.dependency_overrides.clear()
        chat_rate_limiter.requests.clear()