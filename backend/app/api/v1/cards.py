
from fastapi import APIRouter, Depends

from app.database.repositories.cards import get_cards_by_customer
from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)
from app.schemas.card import CardsListResponse

router = APIRouter(prefix="/cards", tags=["Cards"])


@router.get("/", response_model=CardsListResponse)
async def list_customer_cards(
    identity: CustomerIdentity = Depends(get_current_customer),
):
    cards = get_cards_by_customer(identity.customer_id)

    return CardsListResponse(
        success=True,
        total_cards=len(cards),
        cards=cards,
    )
