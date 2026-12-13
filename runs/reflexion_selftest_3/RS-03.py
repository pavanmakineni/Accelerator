from datetime import date, timedelta

def is_business_day(d: date, holidays: set) -> bool:
    """Check if a date is a business day (Monday to Friday and not a holiday)."""
    return d.weekday() < 5 and d not in holidays

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("Number of business days to add should not be negative.")
    
    # If n is 0, return start if it's a business day, otherwise find the next business day
    if n == 0:
        return start if is_business_day(start, holidays) else add_business_days(start, 1, holidays)

    # Start from the day after 'start'
    current_date = start + timedelta(days=1)
    business_days_added = 0
    
    while business_days_added < n:
        # Check if the current date is a business day
        if is_business_day(current_date, holidays):
            business_days_added += 1
        if business_days_added < n:  # Only increment if we need more business days
            current_date += timedelta(days=1)
    
    return current_date

# Example usage
if __name__ == "__main__":
    print(add_business_days(date(2026, 11, 25), 1, {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}))  # -> date(2026, 11, 27)
    print(add_business_days(date(2026, 11, 27), 1, set()))  # -> date(2026, 11, 30)
    print(add_business_days(date(2026, 11, 28), 0, set()))  # -> date(2026, 11, 30)
