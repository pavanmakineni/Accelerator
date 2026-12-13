from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    customer_events = {'deposit', 'withdrawal', 'transfer', 'login', 'contact'}
    
    # Filter events to only include the relevant customer-initiated events dated up to today
    valid_activity_dates = [
        event_date for event_date, event_type in events
        if event_date <= today and event_type in customer_events
    ]
    
    # Determine the last activity date
    last_activity = max(valid_activity_dates, default=account_opened)
    
    # Calculate days inactive
    days_inactive = (today - last_activity).days
    
    # Determine the dormancy status
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"
