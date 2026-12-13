from decimal import Decimal
from datetime import datetime, timezone, timedelta

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is greater than zero and a whole multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False
    
    # Define New York timezone with fixed offset
    utc_offset = timedelta(hours=-4 if is_dst(at) else -5)
    new_york_tz = timezone(utc_offset)
    
    # Convert 'at' to New York timezone
    at_ny = at.astimezone(new_york_tz)

    # Calculate the total withdrawals approved for the current New York date
    current_date = at_ny.date()
    total_withdrawals = Decimal("0.00")
    
    for timestamp, withdrawn_amount in history:
        # Convert timestamp from UTC to New York timezone
        timestamp_ny = timestamp.astimezone(new_york_tz)
        if timestamp_ny.date() == current_date:
            total_withdrawals += withdrawn_amount

    # Rule 3: Check if total with the new withdrawal is within the limit of $500
    if total_withdrawals + amount > Decimal("500.00"):
        return False

    return True

def is_dst(date_time: datetime) -> bool:
    """Determine if the given datetime is in Daylight Saving Time in New York."""
    # Check if the date_time is in New York's DST period
    start_dst = datetime(date_time.year, 3, 14, 2, 0, tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=-5)))
    end_dst = datetime(date_time.year, 11, 7, 2, 0, tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=-5)))
    
    # Adjust DST transition to the right Sundays:
    start_dst = start_dst - timedelta(days=start_dst.weekday() + 1)  # Last Sunday of March
    end_dst = end_dst - timedelta(days=end_dst.weekday() + 1)  # First Sunday of November

    return start_dst <= date_time <= end_dst
