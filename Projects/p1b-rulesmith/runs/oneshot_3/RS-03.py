from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("n must be non-negative")

    # Function to check if a given date is a business day
    def is_business_day(dt: date) -> bool:
        return dt.weekday() < 5 and dt not in holidays  # Monday to Friday are business days

    # Start counting from the day after the start date
    current_date = start + timedelta(days=1)
    
    if n == 0:
        # If n is 0, return the start date if it is a business day
        return current_date if is_business_day(current_date) else next_business_day(current_date)

    # Count business days
    business_days_added = 0
    while business_days_added < n:
        if is_business_day(current_date):
            business_days_added += 1
        if business_days_added < n:  # Only move to the next day if we haven't reached n
            current_date += timedelta(days=1)

    return current_date

def next_business_day(current_date: date) -> date:
    # Keep moving until a business day is found
    while not add_business_days(current_date, 1, set()).weekday() < 5:
        current_date += timedelta(days=1)
    return current_date
