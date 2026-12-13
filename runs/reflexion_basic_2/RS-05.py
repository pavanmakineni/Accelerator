from decimal import Decimal
from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date, is_pos: bool, is_foreign: bool) -> date:
    # Check if the account is new
    is_new_account = (first_deposit_date is not None) and (0 <= (notice_date - first_deposit_date).days <= 30)
    
    # Determine the initial deadline based on the conditions
    if is_new_account or is_pos or is_foreign:
        days_to_add = 90
    else:
        days_to_add = 45

    # Calculate the deadline
    deadline = notice_date + timedelta(days=days_to_add)
    
    return deadline

# Example usage
if __name__ == "__main__":
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), False, False))  # -> date(2027, 1, 9)
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), True, False))   # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 25), None, False, True))               # -> date(2027, 2, 23)
