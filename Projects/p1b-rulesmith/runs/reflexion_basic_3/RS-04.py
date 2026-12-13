from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date, holidays: set) -> date:
    # Determine the number of business days to add based on account status
    if first_deposit_date is not None and (0 <= (notice_date - first_deposit_date).days <= 30):
        business_days_to_add = 20  # New account
    else:
        business_days_to_add = 10  # Regular account

    # Start counting from the next day after notice_date
    current_date = notice_date + timedelta(days=1)
    business_days_counted = 0

    # Loop until we have added the required number of business days
    while business_days_counted < business_days_to_add:
        # Check if the current date is a weekday and not a holiday
        if current_date.weekday() < 5 and current_date not in holidays:
            business_days_counted += 1
        # Only increment the date on every iteration
        current_date += timedelta(days=1)

    # The last valid date is the day before the current date after counting
    return current_date - timedelta(days=1)

# Examples to test the function
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))                # -> date(2026, 12, 10)
