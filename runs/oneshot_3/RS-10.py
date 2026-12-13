from decimal import Decimal
from datetime import datetime, timezone, timedelta
import pytz

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False

    # Convert UTC datetime to New York time
    ny_tz = pytz.timezone('America/New_York')
    at_ny_date = at.astimezone(ny_tz).date()

    # Rule 2: Calculate the total of approved withdrawals for the same New York date
    total_withdrawn = Decimal("0.00")
    
    for timestamp, withdrawal_amount in history:
        withdrawal_ny_date = timestamp.astimezone(ny_tz).date()
        if withdrawal_ny_date == at_ny_date:
            total_withdrawn += withdrawal_amount

    # Rule 3: Check if total plus new amount is within the limit of $500.00
    if total_withdrawn + amount > Decimal("500.00"):
        return False

    return True
