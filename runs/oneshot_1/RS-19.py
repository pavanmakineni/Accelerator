from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Filter only customer-initiated events and those before or on 'today'
    customer_initiated_events = [
        event_date for event_date, event_type in events
        if event_date <= today and event_type in {"deposit", "withdrawal", "transfer", "login", "contact"}
    ]
    
    # Determine the last activity date
    if customer_initiated_events:
        last_activity = max(customer_initiated_events)
    else:
        last_activity = account_opened

    # Calculate days inactive
    days_inactive = (today - last_activity).days

    # Determine status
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
