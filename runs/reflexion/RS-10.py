from decimal import Decimal
from datetime import datetime, timezone
import pytz

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Check if amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False
    
    # Convert the input UTC time to New York time
    new_york_tz = pytz.timezone("America/New_York")
    at_ny = at.astimezone(new_york_tz)
    
    # Calculate the total amount withdrawn on the same New York calendar day
    total_withdrawn = Decimal("0.00")
    current_date = at_ny.date()
    
    for timestamp, withdrawal_amount in history:
        withdrawal_date = timestamp.astimezone(new_york_tz).date()
        if withdrawal_date == current_date:
            total_withdrawn += withdrawal_amount

    # Check if the new withdrawal would exceed the daily limit
    if total_withdrawn + amount > Decimal("500.00"):
        return False
    
    return True
