from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Validate reason
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError(f"Invalid reason: {reason}")

    # Rule 2: Dispute date must not be before transaction date
    if dispute_date < transaction_date:
        return False

    # Calculate the maximum allowed chargeback dates
    if reason in {"fraud", "duplicate"}:
        # Rule 3: Open if dispute is within 120 days after transaction date
        return dispute_date <= transaction_date + timedelta(days=120)
    elif reason == "not_received":
        # Rule 4: Determine the start date for the 120 days
        if expected_delivery_date and expected_delivery_date > transaction_date:
            start_date = expected_delivery_date
        else:
            start_date = transaction_date
        
        # Calculate end date: 120 days after the applicable start date
        chargeback_end_date = start_date + timedelta(days=120)

        # The window can never stay open more than 540 days after transaction date
        max_chargeback_date = transaction_date + timedelta(days=540)

        # Check if the dispute date is within the allowed range
        return start_date <= dispute_date <= chargeback_end_date and dispute_date <= max_chargeback_date
        
    return False
