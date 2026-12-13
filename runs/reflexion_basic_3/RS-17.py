from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Validate the reason
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError("Invalid chargeback reason provided.")
    
    # Rule 2: Dispute date must not be before transaction date
    if dispute_date < transaction_date:
        return False
    
    # Calculate the chargeback window based on the reason
    if reason in {"fraud", "duplicate"}:
        # For fraud and duplicate, the window is open for 120 days from the transaction date
        return dispute_date <= transaction_date + timedelta(days=120)
    
    elif reason == "not_received":
        # For not received, determine the starting date for the 120 days
        if expected_delivery_date and expected_delivery_date > transaction_date:
            start_date = expected_delivery_date
        else:
            start_date = transaction_date
            
        # The window can stay open for a maximum of 540 days from the transaction date
        end_date = transaction_date + timedelta(days=540)
        
        return start_date <= dispute_date <= end_date and dispute_date <= start_date + timedelta(days=120)

    return False  # Fallback, should not reach here due to the initial validation
