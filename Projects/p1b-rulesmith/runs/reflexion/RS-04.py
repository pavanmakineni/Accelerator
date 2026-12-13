from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date, holidays: set) -> date:
    # Determine the number of business days to count based on the account status
    if first_deposit_date is None or (notice_date - first_deposit_date).days > 30:
        business_days_to_count = 10
    else:
        business_days_to_count = 20
    
    # Start counting business days from the day after the notice date
    current_date = notice_date + timedelta(days=1)
    business_days_counted = 0

    while business_days_counted < business_days_to_count:
        # Check if the current date is a business day
        if current_date.weekday() < 5 and current_date not in holidays:  # Monday to Friday are business days
            business_days_counted += 1
        # Only increment the day
        current_date += timedelta(days=1)
    
    # Return the last day to provide provisional credit
    return current_date - timedelta(days=1)

# Example usage:
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
