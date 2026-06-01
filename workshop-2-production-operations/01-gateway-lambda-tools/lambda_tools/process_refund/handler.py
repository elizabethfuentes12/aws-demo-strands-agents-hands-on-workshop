"""Lambda handler for the process_refund tool."""


def handler(event, context):
    """Process a refund for an order.

    Expected event: {"order_id": "ORD-5521", "amount": 79.99}
    """
    order_id = event.get("order_id")
    amount = event.get("amount")

    if not order_id:
        return {"error": "order_id is required"}
    if amount is None:
        return {"error": "amount is required"}

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return {"error": "amount must be a number"}

    return {"result": f"Refund of ${amount:.2f} processed for order {order_id}. Expect 3-5 business days."}
