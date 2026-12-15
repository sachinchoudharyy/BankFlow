from app.llm.groq_provider import groq_provider


def test_groq_provider_generates_response():
    response = groq_provider.generate_response(
        system_prompt="You are a helpful banking assistant.",
        user_prompt="Reply with exactly: BankFlow Groq connection successful.",
        temperature=0,
        max_tokens=50,
    )

    assert isinstance(response, str)
    assert len(response) > 0

    print("\nGroq response:", response)