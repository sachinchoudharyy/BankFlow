
from app.database.supabase_client import get_supabase_client


def get_cards_by_customer(customer_id: str):
    response = (
        get_supabase_client()
        .table("cards")
        .select(
            "card_id, account_id, card_type, network, "
            "masked_pan, expiry_month, expiry_year, card_status"
        )
        .eq("customer_id", customer_id)
        .order("card_id", desc=False)
        .execute()
    )

    return response.data
