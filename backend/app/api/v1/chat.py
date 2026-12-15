
import logging

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.graph.routing import initial_state
from app.graph.workflow import bankflow_graph
from app.session_store.conversation_manager import (
    load_conversation,
    add_user_message,
    add_assistant_message,
)

from app.security.rate_limiter import check_chat_rate_limit

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    customer: CustomerIdentity = Depends(get_current_customer),
    _: None = Depends(check_chat_rate_limit),
):
    try:
        # Load previous conversation
        history = load_conversation(
            session_id=customer.session_id,
            customer_id=customer.customer_id,
        )

        # Save current user message
        add_user_message(
            session_id=customer.session_id,
            customer_id=customer.customer_id,
            content=request.query,
        )

        # Initialize workflow state
        state = initial_state(
            customer_id=customer.customer_id,
            session_id=customer.session_id,
            query=request.query,
            messages=[
                {
                    "role": message["role"],
                    "content": message["content"],
                }
                for message in history
            ],
        )

        result = bankflow_graph.invoke(state)

        assistant_response = result.get("agent_response", "")

        if result.get("status") == "error":
            raise HTTPException(
                status_code=503,
                detail=assistant_response or "Unable to process your request.",
            )

        # Save assistant response
        add_assistant_message(
            session_id=customer.session_id,
            customer_id=customer.customer_id,
            content=assistant_response,
        )

        return ChatResponse(
            success=True,
            response=assistant_response,
            intent=result.get("intent", "general"),
            status=result.get("status", "completed"),
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Chat workflow execution failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to process your request right now.",
        )
