from datetime import datetime, date, timedelta
import pytz

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define the timezone for New York
    new_york_tz = pytz.timezone('America/New_York')
    
    # Convert the submitted_at to New York local time
    local_time = submitted_at.astimezone(new_york_tz)
    
    # Define the cutoff time
    cutoff_time = local_time.replace(hour=17, minute=0, second=0, microsecond=0)
    
    # Check if it's a business day and before the cutoff
    if local_time.date() not in holidays and local_time.weekday() < 5 and local_time < cutoff_time:
        return local_time.date()
    
    # If we reached here, it means it's either a weekend, holiday, or after the cutoff
    # We will move to the next business day
    next_day = local_time.date() + timedelta(days=1)
    
    # Keep finding the next business day
    while next_day in holidays or next_day.weekday() >= 5:
        next_day += timedelta(days=1)
        
    return next_day

# Example usage
if __name__ == '__main__':
    print(wire_value_date(datetime(2026, 11, 25, 21, 30, tzinfo=pytz.utc), {date(2026, 11, 26)}))  # -> date(2026, 11, 25)
    print(wire_value_date(datetime(2026, 11, 25, 22, 0, tzinfo=pytz.utc), {date(2026, 11, 26)}))  # -> date(2026, 11, 27)
    print(wire_value_date(datetime(2026, 11, 28, 15, 0, tzinfo=pytz.utc), set()))  # -> date(2026, 11, 30)
