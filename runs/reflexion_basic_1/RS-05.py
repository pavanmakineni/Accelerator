from datetime import date, timedelta

def investigation_deadline(notice_date: date, first_deposit_date: date, is_pos: bool, is_foreign: bool) -> date:
    # Calculate the base deadline as 45 days after the notice date
    base_deadline = notice_date + timedelta(days=45)
    
    # Check if the account is new, if it's a POS transaction, or if it's foreign
    is_new_account = first_deposit_date is not None and (notice_date - first_deposit_date).days <= 30
    if is_new_account or is_pos or is_foreign:
        # If any of the conditions are true, then extend the deadline to 90 days
        extended_deadline = notice_date + timedelta(days=90)
        return extended_deadline
    
    # Otherwise, return the base deadline
    return base_deadline

# Example tests
if __name__ == "__main__":
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), False, False))  # -> date(2027, 1, 9)
    print(investigation_deadline(date(2026, 11, 25), date(2020, 1, 1), True, False))   # -> date(2027, 2, 23)
    print(investigation_deadline(date(2026, 11, 25), None, False, True))               # -> date(2027, 2, 23)
