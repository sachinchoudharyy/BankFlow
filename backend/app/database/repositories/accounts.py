
from app.database.supabase_client import get_supabase_client


def get_accounts_by_customer(customer_id: str):
    response = (
        get_supabase_client()
        .table("accounts")
        .select(
            "account_id, account_type, currency, balance, "
            "account_status, branch_code, opened_date"
        )
        .eq("customer_id", customer_id)
        .order("opened_date", desc=True)
        .execute()
    )

    return response.data
