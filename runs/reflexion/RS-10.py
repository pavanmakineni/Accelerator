from decimal import Decimal
from datetime import datetime, timezone, timedelta

def is_dst(dt: datetime) -> bool:
    """Determine if the given datetime is in Daylight Saving Time."""
    year = dt.year
    # Second Sunday in March
    dst_start = datetime(year, 3, 14, 2, 0, 0, tzinfo=timezone.utc)
    dst_start -= timedelta(days=dst_start.weekday() + 2)  # Go back to second Sunday
    
    # First Sunday in November
    dst_end = datetime(year, 11, 7, 2, 0, 0, tzinfo=timezone.utc)
    dst_end -= timedelta(days=dst_end.weekday() + 1)  # Go back to first Sunday

    return dst_start <= dt < dst_end

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is a positive whole multiple of $20
    if amount <= 0 or amount % 20 != 0:
        return False

    # Define New York time offset (EST is UTC-5, EDT is UTC-4)
    if is_dst(at):
        ny_offset = timedelta(hours=-4)
    else:
        ny_offset = timedelta(hours=-5)

    # Convert UTC time to New York time
    at_ny = at + ny_offset

    # Get the New York date
    at_ny_date = at_ny.date()

    # Calculate the total withdrawals for the current New York date
    total_withdrawn = Decimal("0.00")
    
    for timestamp, amt in history:
        # Convert timestamp to New York time
        history_ny = timestamp + ny_offset
        
        # Only consider withdrawals from the same New York date
        if history_ny.date() == at_ny_date:
            total_withdrawn += amt

    # Rule 2: Check if total withdrawals plus new amount exceed $500.00
    if total_withdrawn + amount > Decimal("500.00"):
        return False

    return True
