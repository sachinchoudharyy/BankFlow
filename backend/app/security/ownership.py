
from fastapi import HTTPException, status

from app.database.supabase_client import get_supabase_client


def verify_account_ownership(customer_id: str, account_id: str):
    response = (
        get_supabase_client()
        .table("accounts")
        .select("account_id")
        .eq("account_id", account_id)
        .eq("customer_id", customer_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account does not belong to this customer.",
        )

    return True
