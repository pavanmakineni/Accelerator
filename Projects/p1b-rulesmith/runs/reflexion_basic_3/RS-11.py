from datetime import datetime, date, timezone, timedelta

def is_ny_business_day(check_date: date, holidays: set) -> bool:
    return check_date.weekday() < 5 and check_date not in holidays

def ny_offset(dt: datetime) -> timedelta:
    """Return New York timezone offset for the given datetime."""
    # New York switches to daylight saving time on the second Sunday in March
    # and returns to standard time on the first Sunday in November.
    year = dt.year
    dst_start = datetime(year, 3, 1, tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=-5)))
    dst_start = dst_start.replace(day=14 - dst_start.weekday())
    dst_end = datetime(year, 11, 1, tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=-4)))
    dst_end = dst_end.replace(day=7 - dst_end.weekday())

    if dst_start <= dt < dst_end:  # Daylight Saving Time
        return timedelta(hours=-4)
    else:  # Standard Time
        return timedelta(hours=-5)

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Convert submitted_at to New York time
    ny_tz_offset = ny_offset(submitted_at)
    local_time = submitted_at.astimezone(timezone(ny_tz_offset))

    # Define cutoff time (5:00 PM New York time)
    cutoff_time = local_time.replace(hour=17, minute=0, second=0, microsecond=0)

    if local_time < cutoff_time and is_ny_business_day(local_time.date(), holidays):
        # Wire goes out today
        return local_time.date()
    else:
        # Move to the next business day
        next_day = local_time.date() + timedelta(days=1)
        
        # Keep advancing until we find a business day
        while not is_ny_business_day(next_day, holidays):
            next_day += timedelta(days=1)
        
        return next_day
