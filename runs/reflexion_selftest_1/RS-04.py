from datetime import date, timedelta

def is_business_day(current_date: date, holidays: set) -> bool:
    return current_date.weekday() < 5 and current_date not in holidays

def provisional_credit_deadline(notice_date: date, first_deposit_date: date, holidays: set) -> date:
    if first_deposit_date is not None and (0 <= (notice_date - first_deposit_date).days <= 30):
        days_to_count = 20
    else:
        days_to_count = 10

    current_date = notice_date
    business_days_counted = 0

    while business_days_counted < days_to_count:
        current_date += timedelta(days=1)
        if is_business_day(current_date, holidays):
            business_days_counted += 1

    return current_date

# Example usage:
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
