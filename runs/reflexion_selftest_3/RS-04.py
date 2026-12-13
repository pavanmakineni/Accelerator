from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date: date, holidays: set) -> date:
    # Determine the deadline period based on whether the account is new or not
    if first_deposit_date is None or (notice_date - first_deposit_date).days > 30:
        deadline_days = 10
    else:
        deadline_days = 20
    
    current_date = notice_date
    business_days_counted = 0
    
    while business_days_counted < deadline_days:
        current_date += timedelta(days=1)  # Move to the next day
        # Check if current_date is a business day
        if current_date.weekday() < 5 and current_date not in holidays:  # Weekday is 0-6, Mon-Sun
            business_days_counted += 1
    
    return current_date

# Example usage
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
