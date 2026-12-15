from langgraph.graph import StateGraph, START, END

from app.graph.state import BankFlowState
from app.graph.nodes import coordinator_node
from app.graph.conditions import route_by_intent

from app.agents.accounts_agent import accounts_agent_node
from app.agents.transaction_agent import transaction_agent_node
from app.agents.service_agent import service_agent_node


def general_node(state: BankFlowState) -> dict:
    return {
        "agent_response": (
            "I can help you with accounts, transactions, "
            "cards, loans and banking services."
        ),
        "status": "completed",
    }


def error_node(state: BankFlowState) -> dict:
    return {
        "agent_response": (
            "I'm unable to process your request right now. "
            "Please try again."
        ),
        "status": "error",
    }

def build_workflow():
    builder = StateGraph(BankFlowState)

    # Register nodes
    builder.add_node("coordinator", coordinator_node)
    builder.add_node("accounts_agent", accounts_agent_node)
    builder.add_node("transaction_agent", transaction_agent_node)
    builder.add_node("service_agent", service_agent_node)
    builder.add_node("general", general_node)

    # Workflow entry
    builder.add_edge(START, "coordinator")

    # Route query to the correct agent
    builder.add_conditional_edges(
        "coordinator",
        route_by_intent,
        {
            "accounts": "accounts_agent",
            "transactions": "transaction_agent",
            "services": "service_agent",
            "general": "general",
            "error": "error",
        },
    )

    # End workflow after agent execution
    builder.add_edge("accounts_agent", END)
    builder.add_edge("transaction_agent", END)
    builder.add_edge("service_agent", END)
    builder.add_edge("general", END)
    builder.add_node("error", error_node)
    builder.add_edge("error", END)

    return builder.compile()


bankflow_graph = build_workflow()