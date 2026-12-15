
import os

from dotenv import load_dotenv
from groq import Groq

from app.security.pii_redaction import redact_pii

load_dotenv()


class GroqProvider:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL")

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is missing in .env")

        if not self.model:
            raise RuntimeError("GROQ_MODEL is missing in .env")

        self.client = Groq(api_key=api_key)

    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        max_tokens: int = 300,
    ) -> str:

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": redact_pii(system_prompt),
                },
                {
                    "role": "user",
                    "content": redact_pii(user_prompt),
                },
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty response.")

        return content.strip()

    def generate_chat_response(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 500,
    ) -> str:

        safe_messages = [
            {
                **message,
                "content": redact_pii(message["content"]),
            }
            for message in messages
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": redact_pii(system_prompt),
                },
                *safe_messages,
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty response.")

        return content.strip()


groq_provider = GroqProvider()
