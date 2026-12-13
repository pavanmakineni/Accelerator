from decimal import Decimal, ROUND_DOWN
from datetime import date

def cashback(transactions: list) -> Decimal:
    quarters = {}
    
    # Classify transactions into quarters and categories
    for transaction_date, category, amount in transactions:
        # Convert category to lowercase for case insensitive comparison
        category = category.lower()
        
        # Calculate the quarter (1-4)
        quarter = (transaction_date.month - 1) // 3 + 1
        year = transaction_date.year
        
        # Create a key for the quarter in the format YYYY-Q
        quarter_key = (year, quarter)
        
        if quarter_key not in quarters:
            quarters[quarter_key] = {}
        
        # Initialize category if not yet present
        if category not in quarters[quarter_key]:
            quarters[quarter_key][category] = Decimal('0.00')
        
        # Update the net amount
        quarters[quarter_key][category] += amount
    
    total_cashback = Decimal('0.00')

    # Calculate cashback for each quarter
    for (year, quarter), categories in quarters.items():
        for category, net_amount in categories.items():
            if net_amount <= 0:
                continue
            
            if category == 'dining':
                # Calculate dining cashback
                if net_amount <= Decimal('1500.00'):
                    cashback_amount = net_amount * Decimal('0.03')
                else:
                    cashback_amount = (Decimal('1500.00') * Decimal('0.03')) + ((net_amount - Decimal('1500.00')) * Decimal('0.01'))
            elif category == 'grocery':
                # Calculate grocery cashback
                cashback_amount = net_amount * Decimal('0.02')
            else:
                # Other categories
                cashback_amount = net_amount * Decimal('0.01')
            
            total_cashback += cashback_amount
    
    # Truncate total cashback to 2 decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    
    return total_cashback
