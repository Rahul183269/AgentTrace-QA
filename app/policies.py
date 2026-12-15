
def check_refund_eligibility(days_since_purchase: int) -> bool:
    if days_since_purchase < 0:
        raise ValueError("Purchase age cannot be negative")

    return days_since_purchase <= 7
