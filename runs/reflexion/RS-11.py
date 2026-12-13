from datetime import datetime, date, timedelta, timezone

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Convert submitted_at to New York time
    def new_york_offset(year: int, month: int, day: int) -> timedelta:
        # Determine offset based on the date provided
        dt = datetime(year, month, day, tzinfo=timezone.utc)
        # Calculate the second Sunday in March
        second_sunday_march = datetime(year, 3, 1, tzinfo=timezone.utc) + timedelta(days=(6 - datetime(year, 3, 1, tzinfo=timezone.utc).weekday()) % 7 + 7)
        # Calculate the first Sunday in November
        first_sunday_november = datetime(year, 11, 1, tzinfo=timezone.utc) + timedelta(days=(6 - datetime(year, 11, 1, tzinfo=timezone.utc).weekday()) % 7)

        if second_sunday_march <= dt < first_sunday_november:
            return timedelta(hours=-4)  # EDT
        else:
            return timedelta(hours=-5)  # EST

    # Get the New York time offset for the submitted date
    ny_offset = new_york_offset(submitted_at.year, submitted_at.month, submitted_at.day)
    submitted_at_ny = submitted_at.astimezone(timezone(ny_offset))

    # Get New York date and define the cutoff time (5:00 PM New York time)
    ny_date = submitted_at_ny.date()
    cutoff_time_ny = submitted_at_ny.replace(hour=17, minute=0, second=0, microsecond=0)

    # Check if the current New York date is a business day
    is_business_day = (ny_date.weekday() < 5) and (ny_date not in holidays)

    if submitted_at_ny < cutoff_time_ny and is_business_day:
        return ny_date  # Wire goes out the same day
    else:
        # Find the next business day
        next_business_day = ny_date + timedelta(days=1)
        while next_business_day.weekday() >= 5 or next_business_day in holidays:
            next_business_day += timedelta(days=1)
        return next_business_day
