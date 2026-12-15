
from app.llm.groq_provider import groq_provider


def test_groq_provider_generates_response():
    response = groq_provider.client.chat.completions.create(
        model=groq_provider.model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Reply briefly.",
            },
            {
                "role": "user",
                "content": "Say: BankFlow connection successful.",
            },
        ],
        temperature=0,
        max_tokens=150,
    )

    print("\nMODEL:", groq_provider.model)
    print("FINISH REASON:", response.choices[0].finish_reason)
    print("MESSAGE:", response.choices[0].message)
    print("USAGE:", response.usage)

    assert response.choices[0].message.content
