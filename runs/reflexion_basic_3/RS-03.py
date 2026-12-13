from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("Number of business days to add must be non-negative.")
    
    # If n is 0, we need to return the next business day if start is not a business day
    if n == 0:
        if start.weekday() < 5 and start not in holidays:
            return start
        else:
            return next_business_day(start)

    current_date = start
    business_days_added = 0

    while business_days_added < n:
        current_date += timedelta(days=1)
        if current_date.weekday() < 5 and current_date not in holidays:
            business_days_added += 1

    return current_date

def next_business_day(start: date) -> date:
    next_day = start + timedelta(days=1)
    while next_day.weekday() >= 5:  # 5 and 6 are Saturday and Sunday
        next_day += timedelta(days=1)
    return next_day
