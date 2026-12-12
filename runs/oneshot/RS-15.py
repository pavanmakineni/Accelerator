from decimal import Decimal, ROUND_DOWN
from datetime import date

def cashback(transactions: list) -> Decimal:
    # Define cashback rates
    cashback_rates = {
        'dining': (Decimal('0.03'), Decimal('0.01'), Decimal('1500.00')),
        'grocery': (Decimal('0.02'), Decimal('0.01'), Decimal('inf')),
        'default': (Decimal('0.01'), Decimal('0.01'), Decimal('inf')),
    }
    
    # Initialize a dictionary to store net spending per category per quarter
    quarterly_spending = {}

    for transaction_date, category, amount in transactions:
        # Normalize the category to lowercase
        normalized_category = category.lower()
        
        # Get the quarter for the transaction
        quarter = (transaction_date.month - 1) // 3 + 1
        year = transaction_date.year
        
        # Create a unique key for year and quarter
        quarter_key = (year, quarter)
        
        # Initialize the category if not already present
        if quarter_key not in quarterly_spending:
            quarterly_spending[quarter_key] = {}
        
        if normalized_category not in quarterly_spending[quarter_key]:
            quarterly_spending[quarter_key][normalized_category] = Decimal('0.00')
        
        # Update net spending for the category and quarter
        quarterly_spending[quarter_key][normalized_category] += amount

    total_cashback = Decimal('0.00')

    # Calculate cashback based on the net spending per category and quarter
    for (year, quarter), categories in quarterly_spending.items():
        for category, net_amount in categories.items():
            if net_amount <= 0:
                continue
            
            if category in cashback_rates:
                primary_rate, secondary_rate, limit = cashback_rates[category]
            else:
                primary_rate, secondary_rate, limit = cashback_rates['default']

            if net_amount <= limit:
                cashback_amount = net_amount * primary_rate
            else:
                cashback_amount = (limit * primary_rate) + ((net_amount - limit) * secondary_rate)
            
            total_cashback += cashback_amount

    # Round down to two decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    
    return total_cashback
