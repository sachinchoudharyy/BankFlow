
from pydantic import BaseModel


class AccountResponse(BaseModel):
    account_id: str
    account_type: str
    currency: str
    balance: float
    account_status: str
    branch_code: str
    opened_date: str


class AccountsListResponse(BaseModel):
    success: bool
    total_accounts: int
    accounts: list[AccountResponse]
