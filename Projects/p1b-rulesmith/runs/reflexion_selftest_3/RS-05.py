from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Determine if the account is new
    is_new_account = (first_deposit_date is not None and 
                      0 <= (notice_date - first_deposit_date).days <= 30)

    # Determine the deadline duration based on the rules
    if is_new_account or is_pos or is_foreign:
        deadline_days = 90
    else:
        deadline_days = 45

    # Calculate the initial deadline date
    deadline_date = notice_date + timedelta(days=deadline_days)

    # Return the deadline date directly, as it doesn't shift for weekends or holidays
    return deadline_date

# Example usage
if __name__ == "__main__":
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), False, False))  # -> date(2027, 1, 9)
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), True, False))   # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 25), None, False, True))              # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 26), date(2020, 1, 1), False, False))  # -> date(2027, 1, 10)
    print(investigation_deadline(date(2026, 11, 25), date(2026, 10, 30), False, False))  # -> date(2027, 1, 9)
