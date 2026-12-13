from datetime import datetime, date, timedelta, timezone

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define the New York timezone offset
    # Eastern Standard Time (EST) is UTC-5, Eastern Daylight Time (EDT) is UTC-4
    # For simplicity, we create two timezone objects for both offsets
    est = timezone(timedelta(hours=-5))  # Standard time offset (EST)
    edt = timezone(timedelta(hours=-4))  # Daylight saving time offset (EDT)

    # Function to determine if a given date is in daylight saving time
    def is_dst(dt):
        # DST in New York typically starts on the second Sunday in March
        # and ends on the first Sunday in November
        year = dt.year
        dst_start = datetime(year, 3, 14, 2, 0, tzinfo=timezone.utc)  # 2 AM on second Sunday in March
        dst_end = datetime(year, 11, 7, 2, 0, tzinfo=timezone.utc)  # 2 AM on first Sunday in November
        
        while dst_start.weekday() != 6:  # Adjust to the second Sunday
            dst_start -= timedelta(days=1)
        dst_start += timedelta(days=7)

        while dst_end.weekday() != 6:  # Adjust to the first Sunday
            dst_end -= timedelta(days=1)

        return dst_start <= dt <= dst_end

    # Convert submitted_at from UTC to New York time
    if is_dst(submitted_at):
        ny_time = submitted_at.astimezone(edt)
    else:
        ny_time = submitted_at.astimezone(est)

    # Determine the cutoff time in New York time (5:00 PM)
    cutoff_time = ny_time.replace(hour=17, minute=0, second=0, microsecond=0)

    # Check if the current New York date is a holiday or weekend
    if ny_time.weekday() >= 5 or ny_time.date() in holidays:
        # Start with the next day
        ny_date = ny_time.date() + timedelta(days=1)
        while ny_date.weekday() >= 5 or ny_date in holidays:
            ny_date += timedelta(days=1)
    else:
        # If it's a valid business day and before the cutoff time
        if ny_time < cutoff_time:
            ny_date = ny_time.date()
        else:
            # If it's after the cutoff time, move to the next business day
            ny_date = ny_time.date() + timedelta(days=1)
            while ny_date.weekday() >= 5 or ny_date in holidays:
                ny_date += timedelta(days=1)

    return ny_date
