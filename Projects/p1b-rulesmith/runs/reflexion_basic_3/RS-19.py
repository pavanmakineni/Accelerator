from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Valid customer-initiated event types
    valid_events = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Extract dates of customer-initiated events that are not in the future
    activity_dates = [
        event_date for event_date, event_type in events 
        if event_type in valid_events and event_date <= today
    ]
    
    # Determine the last activity date
    if activity_dates:
        last_activity = max(activity_dates)
    else:
        last_activity = account_opened
    
    # Calculate days inactive
    days_inactive = (today - last_activity).days
    
    # Determine the dormancy status based on days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"
