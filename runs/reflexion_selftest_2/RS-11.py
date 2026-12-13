from datetime import date, datetime, timedelta, timezone
import calendar

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # New York timezone offset, considering both standard time and daylight saving
    ny_offset = timedelta(hours=-5) if submitted_at.astimezone(timezone.utc).month in {11, 12, 1} else timedelta(hours=-4)
    
    # Convert submitted_at to New York time
    submitted_ny = submitted_at.astimezone(timezone(ny_offset))
    
    # Get New York date and time
    ny_date = submitted_ny.date()
    ny_time = submitted_ny.time()

    # Define the cutoff time at 5:00 PM New York time as an aware datetime
    cutoff_time = datetime.combine(ny_date, datetime.min.time(), tzinfo=timezone(ny_offset)) + timedelta(hours=17)

    # Check if it's a business day
    is_business_day = (ny_date.weekday() < 5) and (ny_date not in holidays)

    # Determine the value date
    if is_business_day and submitted_ny < cutoff_time:
        return ny_date
    else:
        # Move to the next business day
        next_business_day = ny_date + timedelta(days=1)
        while next_business_day.weekday() >= 5 or next_business_day in holidays:
            next_business_day += timedelta(days=1)
        return next_business_day
