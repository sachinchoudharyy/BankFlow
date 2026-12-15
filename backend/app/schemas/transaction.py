
from pydantic import BaseModel


class TransactionResponse(BaseModel):
    transaction_id: str
    account_id: str
    transaction_date: str
    transaction_type: str
    category: str
    amount: float
    currency: str
    merchant_or_counterparty: str
    status: str
    reference: str


class TransactionsListResponse(BaseModel):
    success: bool
    total_transactions: int
    transactions: list[TransactionResponse]
