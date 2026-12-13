from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Customer-initiated event types
    customer_initiated_types = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Determine the last activity date
    last_activity = account_opened

    for event_date, event_type in events:
        if event_date <= today and event_type in customer_initiated_types:
            last_activity = max(last_activity, event_date)

    # Calculate days inactive
    days_inactive = (today - last_activity).days

    # Determine the status based on days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"

# Example usage
if __name__ == "__main__":
    print(dormancy_status(date(2020, 1, 1), [(date(2026, 6, 1), "deposit")], date(2026, 11, 25)))
    print(dormancy_status(date(2020, 1, 1), [(date(2025, 6, 1), "deposit"), (date(2026, 10, 1), "interest")], date(2026, 11, 25)))
    print(dormancy_status(date(2020, 1, 1), [], date(2026, 11, 25)))
