
from datetime import date
from uuid import uuid4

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


def create_service_request(
    customer_id: str,
    account_id: str,
    request_type: str,
    details: str,
):
    request = {
        "request_id": f"SRV-{uuid4().hex[:12].upper()}",
        "customer_id": customer_id,
        "account_id": account_id,
        "request_type": request_type,
        "request_status": "Pending",
        "created_at": date.today().isoformat(),
        "details": details,
    }

    response = (
        get_supabase_client()
        .table("service_requests")
        .insert(request)
        .execute()
    )

    return response.data[0] if response.data else None
