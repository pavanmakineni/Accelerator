from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Define customer-initiated event types
    customer_initiated_events = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Filter valid events (customer-initiated and not dated after 'today')
    valid_events = [
        event_date for event_date, event_type in events
        if event_type in customer_initiated_events and event_date <= today
    ]
    
    # Determine last activity date
    if valid_events:
        last_activity = max(valid_events)
    else:
        last_activity = account_opened
    
    # Calculate days inactive
    days_inactive = (today - last_activity).days
    
    # Determine dormancy status based on days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"

# Example tests
if __name__ == "__main__":
    print(dormancy_status(date(2020, 1, 1), [(date(2026, 6, 1), "deposit")], date(2026, 11, 25)))  # -> "active"
    print(dormancy_status(date(2020, 1, 1), [(date(2025, 6, 1), "deposit"), (date(2026, 10, 1), "interest")], date(2026, 11, 25)))  # -> "dormant"
    print(dormancy_status(date(2020, 1, 1), [], date(2026, 11, 25)))  # -> "escheat_review"
