
import asyncio
import os
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVERS = [
    (
        "Accounts",
        "app.mcp_servers.accounts_server",
        "get_customer_accounts_tool",
        {"customer_id": "CUST0001"},
    ),
    (
        "Transactions",
        "app.mcp_servers.transactions_server",
        "generate_statement_tool",
        {
            "customer_id": "CUST0001",
            "account_id": "ACC00001",
            "limit": 10,
        },
    ),
    (
        "Services",
        "app.mcp_servers.services_server",
        "get_customer_cards_tool",
        {"customer_id": "CUST0001"},
    ),
]


async def run_server(name, module, tool_name, arguments):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", module],
        env=os.environ.copy(),
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            tool_names = [tool.name for tool in tools.tools]

            assert tool_name in tool_names, (
                f"{tool_name} not found in {name} MCP server"
            )

            result = await session.call_tool(
                tool_name,
                arguments=arguments,
            )

            assert not result.isError, (
                f"{name} MCP tool failed: {result.content}"
            )



@pytest.mark.asyncio
async def test_all_mcp_servers():
    for name, module, tool_name, arguments in SERVERS:
        try:
            await asyncio.wait_for(
                run_server(name, module, tool_name, arguments),
                timeout=45,
            )
        except TimeoutError:
            pytest.fail(f"{name} MCP server timed out after 45 seconds")

