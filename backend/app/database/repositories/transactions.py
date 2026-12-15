
from app.database.supabase_client import get_supabase_client


def get_transactions_by_customer(
    customer_id: str,
    limit: int = 20,
):
    response = (
        get_supabase_client()
        .table("transactions")
        .select(
            "transaction_id, account_id, transaction_date, "
            "transaction_type, category, amount, currency, "
            "merchant_or_counterparty, status, reference"
        )
        .eq("customer_id", customer_id)
        .order("transaction_date", desc=True)
        .limit(limit)
        .execute()
    )

    return response.data
