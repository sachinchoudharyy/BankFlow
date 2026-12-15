
from app.database.repositories.customers import get_customer_by_id


def verify_customer(customer_id: str, full_name: str):
    customer = get_customer_by_id(customer_id.strip())

    if not customer:
        return None

    if customer["full_name"].strip().casefold() != full_name.strip().casefold():
        return None

    if customer["customer_status"] != "active":
        return None

    return {
        "customer_id": customer["customer_id"],
        "full_name": customer["full_name"],
    }
