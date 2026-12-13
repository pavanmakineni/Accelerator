from datetime import date

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    # Validate the reason
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError("Invalid reason provided. Accepted reasons are: 'fraud', 'not_received', 'duplicate'.")

    # Rule 2: Dispute date must be on or after transaction date
    if dispute_date < transaction_date:
        return False

    if reason in {"fraud", "duplicate"}:
        # Rule 3: Chargeback window for fraud/duplicate
        return (dispute_date - transaction_date).days <= 120

    elif reason == "not_received":
        # Rule 4: Chargeback window for not received items
        if expected_delivery_date and expected_delivery_date > transaction_date:
            chargeback_start_date = expected_delivery_date
        else:
            chargeback_start_date = transaction_date

        # The latest possible chargeback date
        latest_chargeback_date = chargeback_start_date.replace(day=chargeback_start_date.day + 540)
        
        # Check if dispute date is within the limits
        return (dispute_date - chargeback_start_date).days <= 120 and dispute_date <= latest_chargeback_date

    return False

# Example usages
if __name__ == "__main__":
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 1)))  # True
    print(chargeback_window_open("fraud", date(2026, 1, 1), date(2026, 5, 2)))  # False
    # print(chargeback_window_open("chargeback", date(2026, 1, 1), date(2026, 2, 1)))  # Raises ValueError
