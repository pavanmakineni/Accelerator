from datetime import date, timedelta

def is_business_day(dt: date, holidays: set) -> bool:
    return dt.weekday() < 5 and dt not in holidays  # Mon-Fri are 0-4

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("n must be non-negative")

    if n == 0:
        if is_business_day(start, holidays):
            return start
        else:
            next_day = start + timedelta(days=1)
            while not is_business_day(next_day, holidays):
                next_day += timedelta(days=1)
            return next_day

    current_day = start
    days_added = 0

    while days_added < n:
        current_day += timedelta(days=1)
        if is_business_day(current_day, holidays):
            days_added += 1

    return current_day
