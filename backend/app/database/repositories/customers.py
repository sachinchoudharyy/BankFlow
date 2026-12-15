
from app.database.supabase_client import get_supabase_client


def get_customer_by_id(customer_id: str):
    response = (
        get_supabase_client()
        .table("customers")
        .select("customer_id, full_name, customer_status")
        .eq("customer_id", customer_id)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None
