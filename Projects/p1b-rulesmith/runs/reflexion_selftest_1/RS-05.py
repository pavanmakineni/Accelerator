from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Determine base deadline in days
    if (first_deposit_date is not None and (0 <= (notice_date - first_deposit_date).days <= 30)) or is_pos or is_foreign:
        deadline_days = 90
    else:
        deadline_days = 45

    # Calculate preliminary deadline
    preliminary_deadline = notice_date + timedelta(days=deadline_days)

    return preliminary_deadline
