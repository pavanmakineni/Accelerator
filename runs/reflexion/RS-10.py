from decimal import Decimal
from datetime import datetime, timezone, timedelta

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if the amount is greater than zero and a multiple of $20
    if amount <= 0 or amount % Decimal('20') != 0:
        return False
    
    # Convert UTC datetime to New York time
    UTC_OFFSET = timedelta(hours=-5)  # Standard time offset
    DST_OFFSET = timedelta(hours=-4)  # Daylight saving time offset
    at_ny = at.astimezone(timezone(UTC_OFFSET))  # Initially assume standard time
    ny_date = at_ny.date()

    # Adjust for daylight saving time
    if (ny_date >= datetime(at.year, 3, 14, tzinfo=timezone.utc).date() and
            ny_date < datetime(at.year, 11, 7, tzinfo=timezone.utc).date()):
        at_ny = at.astimezone(timezone(DST_OFFSET))  # Apply DST
    else:
        at_ny = at.astimezone(timezone(UTC_OFFSET))  # Standard time

    # Calculate the total withdrawals for the same New York date
    total_withdrawn = Decimal('0.00')
    
    for timestamp, withdrawal_amount in history:
        withdrawal_ny = timestamp.astimezone(timezone(DST_OFFSET if (timestamp.date() >= datetime(timestamp.year, 3, 14).date() and
                                                                            timestamp.date() < datetime(timestamp.year, 11, 7).date())
                                                              else UTC_OFFSET))
        if withdrawal_ny.date() == at_ny.date():
            total_withdrawn += withdrawal_amount

    # Rule 2: Check if total withdrawn plus new amount is within the daily limit
    return total_withdrawn + amount <= Decimal('500.00')
