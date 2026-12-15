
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
    / "transaction_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    TRANSACTION_PROMPT = file.read()


async def get_transactions_from_mcp(customer_id: str) -> list[dict]:
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_servers.transactions_server"],
        env=os.environ.copy(),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "get_customer_transactions_tool",
                arguments={
                    "customer_id": customer_id,
                    "limit": 10,
                },
            )

            if result.isError:
                raise RuntimeError("Transactions MCP tool execution failed")

            if result.structuredContent is not None:
                data = result.structuredContent
                if isinstance(data, dict) and "result" in data:
                    data = data["result"]
                return data

            if result.content and hasattr(result.content[0], "text"):
                return json.loads(result.content[0].text)

            return []


def transaction_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]

    try:
        transactions = asyncio.run(
            get_transactions_from_mcp(customer_id)
        )

        if not transactions:
            return {
                "agent_response": "No transactions found for your profile.",
                "status": "completed",
            }

        transaction_context = "\n".join(
            [
                (
                    f"Transaction ID: {transaction['transaction_id']}, "
                    f"Date: {transaction['transaction_date']}, "
                    f"Type: {transaction['transaction_type']}, "
                    f"Category: {transaction['category']}, "
                    f"Amount: {transaction['currency']} "
                    f"{transaction['amount']}, "
                    f"Merchant: {transaction['merchant_or_counterparty']}, "
                    f"Status: {transaction['status']}"
                )
                for transaction in transactions
            ]
        )

        messages = list(state.get("messages", []))

        messages.append({
            "role": "user",
            "content": (
                f"Current query: {state['query']}\n\n"
                f"Verified transaction records:\n{transaction_context}"
            ),
        })

        response = groq_provider.generate_chat_response(
            system_prompt=TRANSACTION_PROMPT,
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
                "I'm unable to retrieve your transaction information "
                "right now. Please try again."
            ),
            "status": "error",
            "error": "Transaction Agent failed.",
        }
