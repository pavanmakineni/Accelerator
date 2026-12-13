from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Rule 1: Validate the reason
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError("Invalid reason provided.")
    
    # Rule 2: Check if dispute date is before transaction date
    if dispute_date < transaction_date:
        return False

    # Rule 3: Handle fraud and duplicate
    if reason in {"fraud", "duplicate"}:
        return (dispute_date - transaction_date).days <= 120
    
    # Rule 4: Handle not_received
    if reason == "not_received":
        # Determine the start date for the 120 days
        start_date = max(transaction_date, expected_delivery_date) if expected_delivery_date else transaction_date
        
        # Calculate the 540 days limit
        limit_date = transaction_date + timedelta(days=540)
        
        # Check the dispute date against the chargeback windows
        return (start_date <= dispute_date <= limit_date) and (dispute_date - start_date).days <= 120

# Example tests
if __name__ == "__main__":
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 1)))  # True
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 2)))  # False
    try:
        print(chargeback_window_open("chargeback", date(2026, 1, 1), date(2026, 2, 1)))  # ValueError
    except ValueError as e:
        print(e)  # Output the error message
