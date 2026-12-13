from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Define the activity types that count
    active_event_types = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Filter the events to only include customer-initiated activities before today
    valid_events = [
        event_date for event_date, event_type in events
        if event_date <= today and event_type in active_event_types
    ]
    
    # Determine the last activity date
    last_activity = max(valid_events, default=account_opened)
    
    # Calculate days inactive
    days_inactive = (today - last_activity).days
    
    # Determine the status based on days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"
