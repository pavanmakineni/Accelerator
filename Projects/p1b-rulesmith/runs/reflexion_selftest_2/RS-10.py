from decimal import Decimal
from datetime import datetime, timezone, timedelta

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % 20 != 0:
        return False
    
    # Define New York timezone offsets for standard time and daylight saving time
    # New York is UTC-5 normally and UTC-4 during daylight saving time
    ny_standard_offset = timezone(timedelta(hours=-5))
    ny_dst_offset = timezone(timedelta(hours=-4))
    
    # Determine the New York time and date for the given timestamp 'at'
    utc_time = at.astimezone(timezone.utc)
    if utc_time.astimezone(ny_standard_offset).dst() != timedelta(0):
        ny_time = utc_time.astimezone(ny_dst_offset)
    else:
        ny_time = utc_time.astimezone(ny_standard_offset)
    
    ny_date = ny_time.date()
    
    # Calculate total approved withdrawals for the New York date
    total_withdrawals = sum(
        amount for timestamp, amount in history
        if timestamp.astimezone(ny_standard_offset).date() == ny_date or
           timestamp.astimezone(ny_dst_offset).date() == ny_date
    )
    
    # Rule 2: Check if total withdrawals plus new amount exceed the daily limit of $500
    if total_withdrawals + amount > Decimal("500.00"):
        return False
    
    return True
