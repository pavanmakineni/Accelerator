from datetime import datetime, date, timedelta, timezone

def wire_value_date(submitted_at: datetime, holidays: set) -> date:
    # Define New York timezone offsets
    utc_offset_standard = timezone(timedelta(hours=-5))
    utc_offset_daylight = timezone(timedelta(hours=-4))

    # Determine if the given datetime is in daylight saving time
    def is_daylight_saving(dt: datetime) -> bool:
        year = dt.year
        # Calculate the second Sunday in March
        march_start = datetime(year, 3, 1, tzinfo=timezone.utc)
        march_third = march_start + timedelta(days=(14 - march_start.weekday()) % 7 + 7)
        dst_start = march_third.replace(tzinfo=timezone.utc)

        # Calculate the first Sunday in November
        november_start = datetime(year, 11, 1, tzinfo=timezone.utc)
        november_first = november_start + timedelta(days=(7 - november_start.weekday()) % 7)
        dst_end = november_first.replace(tzinfo=timezone.utc)

        return dst_start <= dt < dst_end

    # Determine New York local time from UTC submitted_at
    if is_daylight_saving(submitted_at):
        submitted_ny = submitted_at.astimezone(utc_offset_daylight)
    else:
        submitted_ny = submitted_at.astimezone(utc_offset_standard)

    # Define cutoff time (5:00 PM) in New York local time
    cutoff_time = submitted_ny.replace(hour=17, minute=0, second=0, microsecond=0)

    # Determine if the submitted wire is before the cutoff time on a business day
    if submitted_ny < cutoff_time and submitted_ny.weekday() < 5 and submitted_ny.date() not in holidays:
        return submitted_ny.date()

    # Getting the next business day
    next_day = submitted_ny.date() + timedelta(days=1)

    # Loop until we find a business day
    while next_day.weekday() >= 5 or next_day in holidays:
        next_day += timedelta(days=1)

    return next_day
