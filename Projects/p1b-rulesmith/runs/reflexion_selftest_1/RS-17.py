from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Step 1: Validate the reason
    if reason not in ["fraud", "not_received", "duplicate"]:
        raise ValueError("Invalid reason for chargeback")

    # Step 2: Check if dispute_date is before transaction_date
    if dispute_date < transaction_date:
        return False

    # Step 3: Handle "fraud" and "duplicate" reasons
    if reason in ["fraud", "duplicate"]:
        return dispute_date <= transaction_date + timedelta(days=120)

    # Step 4: Handle "not_received" reason
    if reason == "not_received":
        if expected_delivery_date and expected_delivery_date > transaction_date:
            effective_date = expected_delivery_date
        else:
            effective_date = transaction_date
        
        # Calculate the end of the chargeback window (540 days after transaction_date)
        end_of_window = transaction_date + timedelta(days=540)

        # Check if the dispute_date is within the limits
        return effective_date <= dispute_date <= end_of_window

    return False  # Fallback (should not be reached due to previous validation)
