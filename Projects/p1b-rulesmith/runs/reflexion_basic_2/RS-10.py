from decimal import Decimal
from datetime import datetime, timedelta, timezone

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: check if amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False

    # Define New York's UTC offset (standard time and daylight saving time)
    # New York is UTC-5 but observes daylight savings time (+1 hour)
    # Get the current offset for New York based on the provided datetime
    ny_offset = timedelta(hours=-5) if at.astimezone(timezone.utc).dst() == timedelta(0) else timedelta(hours=-4)

    # Convert 'at' to New York time and extract the date
    at_ny = at.astimezone(timezone(ny_offset))
    at_date = at_ny.date()

    # Sum approved withdrawals for the same date
    total_withdrawn = Decimal("0.00")
    for timestamp, withdrawal_amount in history:
        # Convert timestamp to New York time and check the date
        timestamp_ny = timestamp.astimezone(timezone(ny_offset))
        if timestamp_ny.date() == at_date:
            total_withdrawn += withdrawal_amount

    # Rule 2: check if the total withdrawn plus the new amount exceeds $500
    if total_withdrawn + amount > Decimal("500.00"):
        return False

    return True
