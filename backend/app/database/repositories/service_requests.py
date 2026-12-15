
from app.database.supabase_client import get_supabase_client


def get_service_requests_by_customer(customer_id: str):
    response = (
        get_supabase_client()
        .table("service_requests")
        .select(
            "request_id, account_id, request_type, "
            "request_status, created_at, details"
        )
        .eq("customer_id", customer_id)
        .order("created_at", desc=True)
        .order("request_id", desc=False)
        .execute()
    )

    return response.data
