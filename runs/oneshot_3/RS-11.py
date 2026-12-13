from decimal import Decimal
from datetime import date, datetime, timedelta, timezone
import pytz

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Convert UTC datetime to New York time
    ny_tz = pytz.timezone('America/New_York')
    submitted_ny = submitted_at.astimezone(ny_tz)
    
    # Define cutoff time: 5 PM NY time
    cutoff_time = submitted_ny.replace(hour=17, minute=0, second=0, microsecond=0)
    
    # Check if submitted time is before or after the cutoff
    if submitted_ny < cutoff_time and submitted_ny.weekday() < 5 and submitted_ny.date() not in holidays:
        return submitted_ny.date()
    
    # If we reach here, we need to find the next business day
    next_business_day = submitted_ny.date() + timedelta(days=1)
    
    # Search for the next business day that is not a weekend or holiday
    while next_business_day.weekday() >= 5 or next_business_day in holidays:
        next_business_day += timedelta(days=1)
        
    return next_business_day
