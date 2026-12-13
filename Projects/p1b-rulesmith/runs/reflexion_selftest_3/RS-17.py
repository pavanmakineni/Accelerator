from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Validate the reason
    if reason not in ("fraud", "not_received", "duplicate"):
        raise ValueError("Invalid chargeback reason")
    
    # Rule 2: Dispute date must not be before transaction date
    if dispute_date < transaction_date:
        return False
    
    # Compute the end date based on the reason
    if reason in ("fraud", "duplicate"):
        end_date = transaction_date + timedelta(days=120)
    elif reason == "not_received":
        if expected_delivery_date and expected_delivery_date > transaction_date:
            start_date = expected_delivery_date
        else:
            start_date = transaction_date
            
        end_date_120 = start_date + timedelta(days=120)
        max_end_date = transaction_date + timedelta(days=540)
        
        # The end date for 'not_received' should be the lesser of the 120 days after the starting point or the 540 days after transaction date
        end_date = min(end_date_120, max_end_date)

    # Check if dispute date is within the chargeback window
    return transaction_date <= dispute_date <= end_date
