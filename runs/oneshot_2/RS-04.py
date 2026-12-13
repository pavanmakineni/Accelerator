from datetime import date, timedelta

def provisional_credit_deadline(notice_date: date, first_deposit_date: date, holidays: set) -> date:
    # Determine how many business days to add based on account age
    if first_deposit_date is not None and (0 <= (notice_date - first_deposit_date).days <= 30):
        business_days_to_add = 20  # New account
    else:
        business_days_to_add = 10  # Regular account

    current_date = notice_date
    business_days_counted = 0

    while business_days_counted < business_days_to_add:
        current_date += timedelta(days=1)
        # Check if it's a business day
        if current_date.weekday() < 5 and current_date not in holidays:  # 0-4 are Monday to Friday
            business_days_counted += 1

    return current_date

# Example usage:
if __name__ == "__main__":
    print(provisional_credit_deadline(date(2026, 11, 25), date(2020, 1, 1), {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
    print(provisional_credit_deadline(date(2026, 11, 25), date(2026, 11, 10), {date(2026, 11, 26)}))  # -> date(2026, 12, 24)
    print(provisional_credit_deadline(date(2026, 11, 25), None, {date(2026, 11, 26)}))  # -> date(2026, 12, 10)
