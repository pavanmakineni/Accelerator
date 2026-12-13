from decimal import Decimal
from datetime import datetime, timezone, timedelta

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is valid
    if amount <= 0 or amount % 20 != 0:
        return False
    
    # Convert UTC time to New York time
    at_ny_time = at.astimezone(timezone(timedelta(hours=-5)))  # Standard time offset for New York
    at_ny_date = at_ny_time.date()

    # Calculate total withdrawals for the day in New York time
    total_withdrawn = Decimal("0.00")
    for timestamp, w_amount in history:
        if timestamp.astimezone(timezone(timedelta(hours=-5))).date() == at_ny_date:
            total_withdrawn += w_amount

    # Rule 2: Check if total withdrawals exceed daily limit
    if total_withdrawn + amount > Decimal("500.00"):
        return False

    # If all checks pass, the withdrawal is allowed
    return True
