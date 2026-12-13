from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date, holidays: set) -> date:
    def is_business_day(d: date) -> bool:
        return d.weekday() < 5 and d not in holidays

    # Determine the number of business days to add
    if first_deposit_date is not None and 0 <= (notice_date - first_deposit_date).days <= 30:
        business_days_to_add = 20
    else:
        business_days_to_add = 10

    # Start counting from the first day after the notice_date
    current_date = notice_date + timedelta(days=1)
    business_days_counted = 0

    while business_days_counted < business_days_to_add:
        if is_business_day(current_date):
            business_days_counted += 1
        current_date += timedelta(days=1)

    # The deadline will be the last counted business day
    return current_date - timedelta(days=1)

# Example usage:
print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
