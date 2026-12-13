from datetime import date, timedelta

def add_business_days(start: date, n: int, holidays: set) -> date:
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    
    # Initialize the initial day to consider
    current_day = start + timedelta(days=1)  # Start the count from the next day
    business_days_counted = 0

    while business_days_counted < n:
        # Check if the current day is a business day
        if current_day.weekday() < 5 and current_day not in holidays:  # Monday to Friday are 0-4
            business_days_counted += 1
            if business_days_counted == n:
                return current_day
        
        # Move to the next day
        current_day += timedelta(days=1)

    # If n is 0, return the start day if it's a business day, otherwise find the next business day
    return current_day if n == 0 else current_day + timedelta(days=1)  # current_day should point to the next business day if n is 0
