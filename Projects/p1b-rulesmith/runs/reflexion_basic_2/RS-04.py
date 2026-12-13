from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date: date, holidays: set) -> date:
    # Determine the number of business days to add based on whether the account is new or not
    if first_deposit_date is not None and 0 <= (notice_date - first_deposit_date).days <= 30:
        business_days_to_add = 20  # New account
    else:
        business_days_to_add = 10  # Regular account

    deadline = notice_date
    added_days = 0

    # Loop until we've added the required number of business days
    while added_days < business_days_to_add:
        deadline += timedelta(days=1)  # Move to the next day
        # Check if the current day is a weekday and not a holiday
        if deadline.weekday() < 5 and deadline not in holidays:  # Monday to Friday are business days
            added_days += 1

    return deadline

# Example Test Cases
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
