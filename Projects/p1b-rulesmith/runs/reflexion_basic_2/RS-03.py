from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("n must be non-negative")
    
    # Function to check if a day is a business day
    def is_business_day(check_date: date) -> bool:
        return check_date.weekday() < 5 and check_date not in holidays
    
    # Start from the day after 'start'
    current_date = start + timedelta(days=1)
    
    if n == 0:
        return current_date if is_business_day(current_date) else get_next_business_day(current_date)

    # Count business days
    business_days_added = 0
    while business_days_added < n:
        if is_business_day(current_date):
            business_days_added += 1
        if business_days_added < n:  # Only move to the next day if we haven't reached n
            current_date += timedelta(days=1)

    return current_date

def get_next_business_day(start: date) -> date:
    current_date = start
    while not (current_date.weekday() < 5):  # While not a business day
        current_date += timedelta(days=1)
    return current_date
