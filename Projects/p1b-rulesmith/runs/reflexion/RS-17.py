from datetime import date

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError("Invalid reason: must be 'fraud', 'not_received', or 'duplicate'.")

    if dispute_date < transaction_date:
        return False

    if reason in {"fraud", "duplicate"}:
        return (dispute_date - transaction_date).days <= 120

    if reason == "not_received":
        if expected_delivery_date and expected_delivery_date > transaction_date:
            start_date = expected_delivery_date
        else:
            start_date = transaction_date
        
        # The end of the period is 540 days after the transaction_date
        end_date = transaction_date + timedelta(days=540)

        return start_date <= dispute_date <= end_date and (dispute_date - start_date).days <= 120

    return False

# Sample tests to verify the function
if __name__ == "__main__":
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 1)))  # True
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 2)))  # False
    try:
        print(chargeback_window_open("chargeback", date(2026, 1, 1), date(2026, 2, 1)))  # ValueError
    except ValueError as e:
        print(e)
