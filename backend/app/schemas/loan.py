
from pydantic import BaseModel


class LoanResponse(BaseModel):
    loan_id: str
    loan_type: str
    principal_amount: float
    outstanding_amount: float
    annual_interest_rate: float
    tenure_months: int
    emi_amount: float
    loan_status: str


class LoansListResponse(BaseModel):
    success: bool
    total_loans: int
    loans: list[LoanResponse]
