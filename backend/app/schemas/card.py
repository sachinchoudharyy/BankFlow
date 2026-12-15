
from pydantic import BaseModel


class CardResponse(BaseModel):
    card_id: str
    account_id: str
    card_type: str
    network: str
    masked_pan: str
    expiry_month: int
    expiry_year: int
    card_status: str


class CardsListResponse(BaseModel):
    success: bool
    total_cards: int
    cards: list[CardResponse]
