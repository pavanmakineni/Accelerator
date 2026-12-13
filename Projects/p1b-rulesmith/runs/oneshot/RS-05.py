from decimal import Decimal
from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Determine the base deadline
    if is_pos or is_foreign or (first_deposit_date is not None and (0 <= (notice_date - first_deposit_date).days <= 30)):
        deadline_days = 90
    else:
        deadline_days = 45

    # Calculate the preliminary deadline
    deadline = notice_date + timedelta(days=deadline_days)

    # Adjust for weekends
    if deadline.weekday() == 5:  # Saturday
        deadline += timedelta(days=2)  # Move to Monday
    elif deadline.weekday() == 6:  # Sunday
        deadline += timedelta(days=1)  # Move to Monday

    return deadline
