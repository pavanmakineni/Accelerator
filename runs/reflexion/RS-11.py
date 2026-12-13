from datetime import datetime, date, timedelta, timezone

def is_business_day(check_date: date, holidays: set) -> bool:
    """Check if the given date is a business day."""
    return check_date.weekday() < 5 and check_date not in holidays

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define New York UTC offset (standard time is UTC-5, daylight saving time is UTC-4)
    # Daylight saving time in New York starts on the second Sunday of March and ends on the first Sunday of November.
    
    # Calculate New York time from UTC
    ny_offset = timedelta(hours=-5)  # Standard time
    if submitted_at.astimezone(timezone.utc).month in (3, 4, 5, 6, 7, 8, 9, 10) and (submitted_at.year > 2020 or (submitted_at.year == 2020 and submitted_at.month >= 3)):
        # Check if it's after the second Sunday in March
        if not (submitted_at.month == 3 and submitted_at.day < 14):
            daylight_saving_start = datetime(submitted_at.year, 3, 1, 12, tzinfo=timezone.utc) + timedelta(days=(6 + (6 - datetime(2022, 3, 1).weekday()) % 7))
            if submitted_at >= daylight_saving_start:
                ny_offset = timedelta(hours=-4)  # Daylight saving time

    # Local New York time in UTC
    submitted_ny_time = submitted_at + ny_offset

    # Define cutoff time (5:00 PM New York time)
    cutoff_time = submitted_ny_time.replace(hour=17, minute=0, second=0, microsecond=0)

    # Get New York date
    submitted_ny_date = submitted_ny_time.date()

    if submitted_ny_time < cutoff_time and is_business_day(submitted_ny_date, holidays):
        return submitted_ny_date
    else:
        # Find the next business day
        next_business_day = submitted_ny_date + timedelta(days=1)
        while not is_business_day(next_business_day, holidays):
            next_business_day += timedelta(days=1)
        
        return next_business_day
