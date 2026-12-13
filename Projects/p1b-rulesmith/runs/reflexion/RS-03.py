from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("Number of business days cannot be negative.")
    
    if n == 0:
        return start if start not in holidays and start.weekday() < 5 else next_business_day(start, holidays)

    current_date = start
    added_days = 0
    
    while added_days < n:
        current_date += timedelta(days=1)
        if current_date not in holidays and current_date.weekday() < 5:
            added_days += 1
            
    return current_date

def next_business_day(start: date, holidays: set) -> date:
    next_day = start + timedelta(days=1)
    while next_day in holidays or next_day.weekday() >= 5:
        next_day += timedelta(days=1)
    return next_day
