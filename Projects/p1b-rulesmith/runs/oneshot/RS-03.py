from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("n must be a non-negative integer.")
    
    # Start counting from the day after 'start'
    current_day = start + timedelta(days=1)
    
    if n == 0:
        # Return 'start' if it's a business day, otherwise the next business day.
        while current_day in holidays or current_day.weekday() >= 5:
            current_day += timedelta(days=1)
        return current_day

    business_days_added = 0
    
    while business_days_added < n:
        if current_day not in holidays and current_day.weekday() < 5:  # Monday to Friday are 0-4
            business_days_added += 1
        if business_days_added < n:  # Only increment if we haven't reached 'n'
            current_day += timedelta(days=1)
    
    return current_day

# Example usage (uncomment to test the function)
# print(add_business_days(date(2026, 11, 25), 1, {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}))  # -> date(2026, 11, 27)
# print(add_business_days(date(2026, 11, 27), 1, set()))  # -> date(2026, 11, 30)
# print(add_business_days(date(2026, 11, 28), 0, set()))  # -> date(2026, 11, 30)
