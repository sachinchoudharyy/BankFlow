
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.graph.state import BankFlowState
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "accounts_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    ACCOUNTS_PROMPT = file.read()


async def get_accounts_from_mcp(customer_id: str) -> list[dict]:
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_servers.accounts_server"],
        env=os.environ.copy(),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "get_customer_accounts_tool",
                arguments={"customer_id": customer_id},
            )

            if result.isError:
                raise RuntimeError("Accounts MCP tool execution failed")

            if result.structuredContent is not None:
                data = result.structuredContent
                if isinstance(data, dict) and "result" in data:
                    data = data["result"]
                return data

            if result.content and hasattr(result.content[0], "text"):
                return json.loads(result.content[0].text)

            return []


def accounts_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]

    try:
        accounts = asyncio.run(get_accounts_from_mcp(customer_id))

        if not accounts:
            return {
                "agent_response": "No accounts found for your profile.",
                "status": "completed",
            }

        account_context = "\n".join(
            [
                (
                    f"Account ID: {account['account_id']}, "
                    f"Type: {account['account_type']}, "
                    f"Balance: {account['currency']} {account['balance']}, "
                    f"Status: {account['account_status']}"
                )
                for account in accounts
            ]
        )

        messages = list(state.get("messages", []))

        messages.append({
            "role": "user",
            "content": (
                f"Current query: {state['query']}\n\n"
                f"Verified account records:\n{account_context}"
            ),
        })

        response = groq_provider.generate_chat_response(
            system_prompt=ACCOUNTS_PROMPT,
            messages=messages,
            temperature=0,
            max_tokens=500,
        )

        return {
            "agent_response": response,
            "status": "completed",
        }

    except Exception:
        return {
            "agent_response": (
                "I'm unable to retrieve your account information right now. "
                "Please try again."
            ),
            "status": "error",
            "error": "Accounts Agent failed.",
        }
