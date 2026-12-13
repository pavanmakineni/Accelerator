from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("Number of business days cannot be negative.")
    
    # Determine the first day to consider
    current_date = start + timedelta(days=1)
    
    if n == 0:
        while current_date in holidays or current_date.weekday() >= 5:
            current_date += timedelta(days=1)
        return current_date
    
    business_days_added = 0
    
    while business_days_added < n:
        if current_date not in holidays and current_date.weekday() < 5:  # Monday to Friday
            business_days_added += 1
        if business_days_added < n:  # Only move to the next day if we still need more business days
            current_date += timedelta(days=1)
    
    return current_date
