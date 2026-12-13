from decimal import Decimal
from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date, holidays: set) -> date:
    # Determine the number of business days to add
    if first_deposit_date is None or (notice_date - first_deposit_date).days > 30:
        business_days_to_add = 10
    else:
        business_days_to_add = 20

    # Function to check if a date is a business day
    def is_business_day(current_date: date) -> bool:
        return (current_date.weekday() < 5) and (current_date not in holidays)

    # Start counting from the day after notice_date
    current_date = notice_date + timedelta(days=1)
    business_days_counted = 0

    # Keep adding days until we reach the required number of business days
    while business_days_counted < business_days_to_add:
        if is_business_day(current_date):
            business_days_counted += 1
        current_date += timedelta(days=1)

    # The deadline is the last counted business day
    return current_date - timedelta(days=1)

# Example usage
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # date(2026, 12, 10)
