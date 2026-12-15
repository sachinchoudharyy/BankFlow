
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.agents.service_context import resolve_service_category
from app.agents.record_resolver import resolve_record
from app.graph.state import BankFlowState
from app.llm.groq_provider import groq_provider


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "llm"
    / "prompts"
    / "service_agent.txt"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    SERVICE_PROMPT = file.read()


async def _get_records_from_mcp(
    customer_id: str,
    tool_name: str,
) -> list[dict]:

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_servers.services_server"],
        env=os.environ.copy(),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments={"customer_id": customer_id},
            )

            if result.isError:
                raise RuntimeError("Services MCP tool execution failed")

            if result.structuredContent is not None:
                data = result.structuredContent
                if isinstance(data, dict) and "result" in data:
                    data = data["result"]
                return data

            if result.content and hasattr(result.content[0], "text"):
                return json.loads(result.content[0].text)

            return []


def get_cards_by_customer(customer_id: str) -> list[dict]:
    return asyncio.run(
        _get_records_from_mcp(
            customer_id,
            "get_customer_cards_tool",
        )
    )


def get_loans_by_customer(customer_id: str) -> list[dict]:
    return asyncio.run(
        _get_records_from_mcp(
            customer_id,
            "get_customer_loans_tool",
        )
    )


def get_service_requests_by_customer(customer_id: str) -> list[dict]:
    return asyncio.run(
        _get_records_from_mcp(
            customer_id,
            "get_customer_service_requests_tool",
        )
    )


def service_agent_node(state: BankFlowState) -> dict:
    customer_id = state["customer_id"]
    query = state.get("query", "").strip()
    history = state.get("messages", [])

    try:
        category = resolve_service_category(query, history)

        if category == "ambiguous":
            return {
                "agent_response": (
                    "Could you clarify whether you're asking about "
                    "your card, loan, or service request?"
                ),
                "status": "completed",
            }

        if category == "cards":
            records = get_cards_by_customer(customer_id)
            id_field = "card_id"
            status_field = "card_status"

        elif category == "loans":
            records = get_loans_by_customer(customer_id)
            id_field = "loan_id"
            status_field = "loan_status"

        else:
            records = get_service_requests_by_customer(customer_id)
            id_field = "request_id"
            status_field = "request_status"

        result = resolve_record(category, records, query)

        if result["status"] == "not_found":
            return {
                "agent_response": "No matching banking record was found.",
                "status": "completed",
            }

        if result["status"] != "selected":
            return {
                "agent_response": (
                    "I found multiple possible records. "
                    "Could you specify which one you mean?"
                ),
                "status": "completed",
            }

        selected_record = result["record"]

        record_context = (
            f"Verified {category} record:\n"
            f"{id_field}: {selected_record[id_field]}\n"
            f"{status_field}: {selected_record[status_field]}\n"
            f"Record details: {selected_record}"
        )

        messages = list(history)
        messages.append({
            "role": "user",
            "content": (
                f"Current query: {query}\n\n"
                f"{record_context}"
            ),
        })

        response = groq_provider.generate_chat_response(
            system_prompt=SERVICE_PROMPT,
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
                "I'm unable to retrieve your banking service information "
                "right now. Please try again."
            ),
            "status": "error",
            "error": "Service Agent failed.",
        }
