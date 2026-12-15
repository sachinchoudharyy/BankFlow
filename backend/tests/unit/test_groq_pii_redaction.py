
from types import SimpleNamespace
from unittest.mock import Mock

from app.llm.groq_provider import GroqProvider


def create_provider():
    provider = GroqProvider.__new__(GroqProvider)
    provider.model = "test-model"
    provider.client = Mock()

    provider.client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="Test response")
                )
            ]
        )
    )

    return provider


def test_generate_response_redacts_pii_before_groq():
    provider = create_provider()

    provider.generate_response(
        system_prompt="You are a banking assistant.",
        user_prompt="My email is sachin@example.com",
    )

    sent_messages = (
        provider.client.chat.completions.create.call_args.kwargs["messages"]
    )

    assert "sachin@example.com" not in str(sent_messages)
    assert "[REDACTED_EMAIL]" in str(sent_messages)


def test_generate_chat_response_redacts_pii_in_history():
    provider = create_provider()

    provider.generate_chat_response(
        system_prompt="You are a banking assistant.",
        messages=[
            {
                "role": "user",
                "content": "My phone is 9876543210",
            },
            {
                "role": "assistant",
                "content": "Thanks for sharing.",
            },
        ],
    )

    sent_messages = (
        provider.client.chat.completions.create.call_args.kwargs["messages"]
    )

    assert "9876543210" not in str(sent_messages)
    assert "[REDACTED_PHONE]" in str(sent_messages)


def test_generate_chat_response_preserves_original_messages():
    provider = create_provider()

    original_messages = [
        {
            "role": "user",
            "content": "My email is sachin@example.com",
        }
    ]

    provider.generate_chat_response(
        system_prompt="Banking assistant",
        messages=original_messages,
    )

    assert original_messages[0]["content"] == (
        "My email is sachin@example.com"
    )
