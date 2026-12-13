from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError("Invalid reason for chargeback")
    
    if dispute_date < transaction_date:
        return False

    if reason in {"fraud", "duplicate"}:
        return (dispute_date - transaction_date).days <= 120

    # Handle "not_received"
    if expected_delivery_date and expected_delivery_date > transaction_date:
        start_date = expected_delivery_date
    else:
        start_date = transaction_date

    # Calculate end date for chargeback window
    end_date = start_date + timedelta(days=120)
    final_end_date = transaction_date + timedelta(days=540)

    # The chargeback window is valid if within 540 days and within 120 days after relevant start date
    return dispute_date <= min(end_date, final_end_date)

# Example usage
if __name__ == "__main__":
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 1)))  # True
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 2)))  # False
    try:
        print(chargeback_window_open("chargeback", date(2026, 1, 1), date(2026, 2, 1)))  # ValueError
    except ValueError as e:
        print(e)
