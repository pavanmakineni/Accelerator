from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Calculate the normal deadline (45 days)
    base_days = 45
    if (first_deposit_date is None or 
            (0 <= (notice_date - first_deposit_date).days <= 30) or 
            is_pos or is_foreign):
        # If account is new, transaction is POS, or foreign, extend to 90 days
        base_days = 90
    
    # Calculate the deadline
    deadline = notice_date + timedelta(days=base_days)
    
    return deadline

# Example test cases
if __name__ == "__main__":
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), False, False))  # -> date(2027, 1, 9)
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), True, False))   # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 25), None, False, True))               # -> date(2027, 2, 23)
