"""Lambda handler for the lookup_customer tool."""

CUSTOMERS = {
    "C-1001": {
        "name": "Sarah Johnson",
        "email": "sarah.johnson@email.com",
        "phone": "555-0142",
        "account_status": "active",
    },
    "C-1002": {
        "name": "Mike Chen",
        "email": "mike.chen@email.com",
        "phone": "555-0198",
        "account_status": "active",
    },
}


def handler(event, context):
    """Look up a customer by their ID.

    Expected event: {"customer_id": "C-1001"}
    """
    customer_id = event.get("customer_id")
    if not customer_id:
        return {"error": "customer_id is required"}

    customer = CUSTOMERS.get(customer_id)
    if not customer:
        return {"result": f"No customer found with ID {customer_id}"}

    return {
        "result": (
            f"Customer: {customer['name']}\n"
            f"Email: {customer['email']}\n"
            f"Phone: {customer['phone']}\n"
            f"Account Status: {customer['account_status']}"
        )
    }
