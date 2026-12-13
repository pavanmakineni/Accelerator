from decimal import Decimal
from datetime import datetime, timezone
import pytz

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Check if amount is greater than zero and a whole multiple of $20
    if amount <= 0 or amount % Decimal("20") != 0:
        return False

    # Convert UTC time to New York time
    new_york_tz = pytz.timezone('America/New_York')
    at_ny_date = at.astimezone(new_york_tz).date()

    # Calculate total withdrawals for this New York date
    total_withdrawn_today = Decimal("0.00")
    for timestamp, withdrawal_amount in history:
        # Convert the withdrawal timestamp to New York time
        withdrawal_ny_date = timestamp.astimezone(new_york_tz).date()
        if withdrawal_ny_date == at_ny_date:
            total_withdrawn_today += withdrawal_amount

    # Check if the total including the new withdrawal exceeds the daily limit
    if total_withdrawn_today + amount > Decimal("500.00"):
        return False

    return True
