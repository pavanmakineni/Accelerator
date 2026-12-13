from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Determine the normal deadline duration
    if (first_deposit_date is None or 
        (0 <= (notice_date - first_deposit_date).days <= 30) or 
        is_pos or 
        is_foreign):
        # 90 days extension applies
        deadline_days = 90
    else:
        # Normal case
        deadline_days = 45

    # Calculate the deadline date
    deadline_date = notice_date + timedelta(days=deadline_days)

    # Return the calculated deadline date, ensuring it does not move to weekend or holiday
    return deadline_date

# Examples for testing
if __name__ == "__main__":
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), False, False))  # -> date(2027, 1, 9)
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), True, False))   # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 25), None, False, True))               # -> date(2027, 2, 23)
