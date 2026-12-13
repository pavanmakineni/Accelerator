from datetime import datetime, date, timedelta, timezone

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define the New York timezone offsets for EST and EDT
    def new_york_time(dt: datetime) -> datetime:
        # Establish New York time with DST handling
        # Standard Time (UTC-5) or Daylight Time (UTC-4)
        if dt.month in {3, 4, 5, 6, 7, 8, 9, 10}:
            if (dt.month > 3 and dt.month < 11) or (
                    dt.month == 3 and (dt.day - datetime(dt.year, 3, 1).isoweekday() >= 8) and
                    (dt.isoweekday() == 7 or dt.day - (7 - dt.isoweekday()) < 0)
            ) or (
                    dt.month == 11 and (dt.day - datetime(dt.year, 11, 1).isoweekday() < 7) and
                    (dt.isoweekday() == 7 or dt.day - (7 - dt.isoweekday()) >= 0)
            ):
                offset = timedelta(hours=-4)  # EDT
            else:
                offset = timedelta(hours=-5)  # EST
        else:
            offset = timedelta(hours=-5)  # EST for other months

        return dt.astimezone(timezone(offset))

    # Convert submitted_at to New York time
    ny_time = new_york_time(submitted_at)

    # Define the cutoff time in New York local time
    cutoff_time = ny_time.replace(hour=17, minute=0, second=0, microsecond=0)

    # Check if current New York date is a business day before cutoff
    is_business_day = (ny_time.weekday() < 5) and (ny_time.date() not in holidays)

    if is_business_day and ny_time < cutoff_time:
        # Before cutoff on a business day
        return ny_time.date()

    # If we reach here, it's either after cutoff or not a business day
    next_day = ny_time.date() + timedelta(days=1)

    # Increment until we find the next business day
    while next_day.weekday() >= 5 or next_day in holidays:
        next_day += timedelta(days=1)

    return next_day
