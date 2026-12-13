from decimal import Decimal, ROUND_DOWN
from datetime import date

def cashback(transactions: list) -> Decimal:
    # Define cashback rates
    rates = {
        'dining': (Decimal('0.03'), Decimal('0.01'), Decimal('1500.00')),
        'grocery': (Decimal('0.02'), Decimal('0.00'), Decimal('0.00')),
    }
    
    default_rate = (Decimal('0.01'), Decimal('0.00'), Decimal('0.00'))

    # This will hold the net spend per category per quarter
    net_spend = {}

    for transaction_date, category, amount in transactions:
        quarter = (transaction_date.month - 1) // 3 + 1
        year = transaction_date.year
        key = (year, quarter, category.lower())  # key for year, quarter, category

        # Initialize if not already present
        if key not in net_spend:
            net_spend[key] = Decimal('0.00')
        
        # Update the net spend for the category
        net_spend[key] += amount

    total_cashback = Decimal('0.00')

    for (year, quarter, category), amount in net_spend.items():
        if amount > 0:
            if category in rates:
                primary_rate, secondary_rate, limit = rates[category]
                # Calculate cashback based on net amount and limits
                if category == 'dining':
                    if amount <= limit:
                        cashback_amount = amount * primary_rate
                    else:
                        cashback_amount = (limit * primary_rate) + ((amount - limit) * secondary_rate)
                else:
                    cashback_amount = amount * primary_rate
            else:
                # Apply default rate for other categories
                primary_rate, secondary_rate, limit = default_rate
                cashback_amount = amount * primary_rate
            
            total_cashback += cashback_amount
    
    # Round down to two decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    
    return total_cashback
