from decimal import Decimal
from datetime import datetime, timedelta, timezone

def is_new_york_daylight_saving_time(dt: datetime) -> bool:
    """Determines if the given UTC datetime is in New York daylight saving time."""
    year = dt.year
    second_sunday_march = datetime(year, 3, 1, tzinfo=timezone.utc) + timedelta(days=(6 - datetime(year, 3, 1).weekday() + 7) % 7 + 7)
    first_sunday_november = datetime(year, 11, 1, tzinfo=timezone.utc) + timedelta(days=(6 - datetime(year, 11, 1).weekday()) % 7)
    return second_sunday_march <= dt < first_sunday_november

def get_new_york_offset(dt: datetime) -> timedelta:
    """Returns the UTC offset for New York based on the provided UTC datetime."""
    return timedelta(hours=-4) if is_new_york_daylight_saving_time(dt) else timedelta(hours=-5)

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Rule 1: Check if amount is a positive integer multiple of 20
    if amount <= 0 or amount % 20 != 0:
        return False

    # Determine the New York date for 'at'
    ny_offset = get_new_york_offset(at)
    ny_date_at = (at + ny_offset).date()

    # Rule 2: Calculate total withdrawals for that New York date
    total_withdrawn_today = Decimal("0.00")
    for timestamp, withdrawn_amount in history:
        # Convert the history timestamp to New York date
        ny_date_withdrawn = (timestamp + get_new_york_offset(timestamp)).date()
        if ny_date_withdrawn == ny_date_at:
            total_withdrawn_today += withdrawn_amount

    # Rule 3: Check if the total allows the new withdrawal
    if total_withdrawn_today + amount > Decimal("500.00"):
        return False

    return True
