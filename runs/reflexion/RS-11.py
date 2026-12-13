from datetime import datetime, date, timedelta, timezone

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define the UTC offset for New York
    # Standard time offset: UTC-5, Daylight Saving Time (DST) offset: UTC-4
    # DST in New York generally starts at 2:00 AM on the second Sunday in March
    # and ends at 2:00 AM on the first Sunday in November.
    
    def is_dst(dt):
        # Check if the given date is in Daylight Saving Time
        year = dt.year
        # DST start is the second Sunday in March
        dst_start = datetime(year, 3, 8, 2, 0, tzinfo=timezone.utc)
        while dst_start.weekday() != 6:  # find the first Sunday
            dst_start -= timedelta(days=1)
        dst_start += timedelta(days=7)  # move to the second Sunday
        
        # DST end is the first Sunday in November
        dst_end = datetime(year, 11, 1, 2, 0, tzinfo=timezone.utc)
        while dst_end.weekday() != 6:  # find the first Sunday
            dst_end += timedelta(days=1)
        
        return dst_start <= dt < dst_end

    # Convert submitted_at to New York time
    utc_offset = timedelta(hours=-4 if is_dst(submitted_at) else -5)
    ny_time = submitted_at + utc_offset

    # Define the cutoff time at 5:00 PM New York time
    cutoff_time = ny_time.replace(hour=17, minute=0, second=0, microsecond=0)

    # Check if it's a business day and before the cutoff
    if ny_time.date() not in holidays and ny_time.weekday() < 5:  # Monday to Friday
        if ny_time < cutoff_time:
            return ny_time.date()
    
    # Otherwise compute the next business day
    next_business_day = ny_time.date() + timedelta(days=1)

    # Increment the day until we find a business day
    while next_business_day in holidays or next_business_day.weekday() >= 5:  # Saturday and Sunday
        next_business_day += timedelta(days=1)

    return next_business_day
