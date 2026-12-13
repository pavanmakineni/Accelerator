from datetime import date

def dormancy_status(account_opened: date, events: list, today: date) -> str:
    # Define the types of customer-initiated events
    customer_initiated_events = {"deposit", "withdrawal", "transfer", "login", "contact"}
    
    # Determine the last activity date from customer-initiated events
    last_activity = account_opened
    
    for event_date, event_type in events:
        if event_date <= today and event_type in customer_initiated_events:
            last_activity = max(last_activity, event_date)
    
    # Calculate the number of days inactive
    days_inactive = (today - last_activity).days
    
    # Determine the dormancy status based on the days inactive
    if days_inactive >= 1095:
        return "escheat_review"
    elif days_inactive >= 365:
        return "dormant"
    else:
        return "active"
