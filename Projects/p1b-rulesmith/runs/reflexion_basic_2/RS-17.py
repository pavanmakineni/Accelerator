from datetime import date, timedelta

def chargeback_window_open(reason: str, transaction_date: date, dispute_date: date, expected_delivery_date=None) -> bool:
    if reason not in {"fraud", "not_received", "duplicate"}:
        raise ValueError(f"Invalid reason: {reason}")

    if dispute_date < transaction_date:
        return False

    if reason in {"fraud", "duplicate"}:
        # Calculate the end of the chargeback window
        end_window_date = transaction_date + timedelta(days=120)
        return dispute_date <= end_window_date

    # For reason 'not_received'
    start_date = transaction_date
    if expected_delivery_date and expected_delivery_date > transaction_date:
        start_date = expected_delivery_date

    end_window_date = transaction_date + timedelta(days=540)
    return start_date <= dispute_date <= end_window_date
