from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Define the customer-initiated event types
    customer_initiated_events = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Initialize the last activity date to the account opened date
    last_activity = account_opened
    
    # Iterate through the events to find the latest customer-initiated event
    for event_date, event_type in events:
        if event_date <= today and event_type in customer_initiated_events:
            last_activity = max(last_activity, event_date)
    
    # Calculate days inactive
    days_inactive = (today - last_activity).days
    
    # Determine the dormancy status based on days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"

# Example test cases
if __name__ == "__main__":
    print(dormancy_status(date(2020, 1, 1), [(date(2026, 6, 1), "deposit")], date(2026, 11, 25)))  # -> "active"
    print(dormancy_status(date(2020, 1, 1), [(date(2025, 6, 1), "deposit"), (date(2026, 10, 1), "interest")], date(2026, 11, 25)))  # -> "dormant"
    print(dormancy_status(date(2020, 1, 1), [], date(2026, 11, 25)))  # -> "escheat_review"
