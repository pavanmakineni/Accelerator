from decimal import Decimal
from datetime import datetime, timezone, timedelta
import pytz

def atm_withdrawal_allowed(history: list, amount: Decimal, at: datetime) -> bool:
    # Check that amount is positive and a multiple of $20
    if amount <= 0 or amount % Decimal('20') != 0:
        return False
    
    # Define the New York timezone
    ny_tz = pytz.timezone('America/New_York')
    
    # Convert `at` to New York time and extract the date
    ny_date = at.astimezone(ny_tz).date()
    
    # Calculate the total approved withdrawals for the New York date
    total_withdrawn_today = Decimal('0.00')
    
    for timestamp, withdrawal_amount in history:
        # Convert timestamp to New York time
        withdrawal_date = timestamp.astimezone(ny_tz).date()
        if withdrawal_date == ny_date:
            total_withdrawn_today += withdrawal_amount
    
    # Check if total still allows for the new withdrawal
    if total_withdrawn_today + amount > Decimal('500.00'):
        return False
    
    return True
