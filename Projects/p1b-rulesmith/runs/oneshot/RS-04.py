from datetime import date, timedelta

def is_business_day(current_date: date, holidays: set) -> bool:
    """Check if a given date is a business day."""
    return current_date.weekday() < 5 and current_date not in holidays  # Monday to Friday are business days

def provisional_credit_deadline(notice_date: date, first_deposit_date: date, holidays: set) -> date:
    """Return the provisional credit deadline based on notice_date and first_deposit_date."""
    if first_deposit_date is None or (notice_date - first_deposit_date).days > 30:
        # 10 business days if not a new account
        business_days_needed = 10
    else:
        # 20 business days if a new account
        business_days_needed = 20
    
    current_date = notice_date  # Start counting from the notice date
    business_days_counted = 0
    
    while business_days_counted < business_days_needed:
        current_date += timedelta(days=1)  # Move to the next day
        if is_business_day(current_date, holidays):
            business_days_counted += 1  # Count this day as a business day
    
    return current_date

# Example usage
if __name__ == "__main__":
    holidays = {date(2026, 11, 26)}  # Example holidays
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), holidays))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), holidays))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, holidays))  # -> date(2026, 12, 10)
