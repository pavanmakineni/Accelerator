from decimal import Decimal
from datetime import date, datetime, timezone
import pytz

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check that amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False
    
    # Convert 'at' to New York time
    new_york_tz = pytz.timezone('America/New_York')
    at_ny = at.astimezone(new_york_tz).date()
    
    # Calculate total withdrawals for the New York date
    total_withdrawals = Decimal("0.00")
    
    for timestamp, withdraw_amount in history:
        # Convert timestamp to New York time
        timestamp_ny = timestamp.astimezone(new_york_tz).date()
        if timestamp_ny == at_ny:
            total_withdrawals += withdraw_amount
    
    # Rule 2: Check if total withdrawals plus the new amount exceed $500
    if total_withdrawals + amount > Decimal("500.00"):
        return False
    
    return True
