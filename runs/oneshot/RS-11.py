from datetime import datetime, date, timedelta, timezone
import pytz

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define New York timezone
    new_york_tz = pytz.timezone('America/New_York')
    
    # Convert submitted at time to New York local time
    local_datetime = submitted_at.astimezone(new_york_tz)
    local_date = local_datetime.date()

    # Check if the local time is before the cutoff time of 5:00 PM
    cutoff_time = local_datetime.replace(hour=17, minute=0, second=0, microsecond=0)
    
    if local_datetime < cutoff_time and local_date.weekday() < 5 and local_date not in holidays:
        return local_date

    # If we miss the cutoff, we need to find the next business day
    next_business_day = local_date + timedelta(days=1)

    # Find the next business day that is not a holiday and is a weekday
    while next_business_day.weekday() >= 5 or next_business_day in holidays:
        next_business_day += timedelta(days=1)

    return next_business_day
