
from app.database.supabase_client import get_supabase_client


def get_loans_by_customer(customer_id: str):
    response = (
        get_supabase_client()
        .table("loans")
        .select(
            "loan_id, loan_type, principal_amount, "
            "outstanding_amount, annual_interest_rate, "
            "tenure_months, emi_amount, loan_status"
        )
        .eq("customer_id", customer_id)
        .order("loan_id", desc=False)
        .execute()
    )

    return response.data
