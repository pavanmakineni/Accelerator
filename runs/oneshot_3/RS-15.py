from decimal import Decimal
from datetime import date

def cashback(transactions: list) -> Decimal:
    # Define rate and categories
    rates = {
        'dining': (Decimal('0.03'), Decimal('0.01'), 1500),
        'grocery': (Decimal('0.02'), Decimal('0.01'), None),
    }

    # Store net spending per category per quarter
    net_spend = {}
    
    # Process each transaction
    for trans_date, category, amount in transactions:
        # Normalize category to lowercase
        category_lower = category.lower()

        # Determine the quarter of the transaction
        quarter = (trans_date.month - 1) // 3 + 1
        year = trans_date.year

        # Create a key for net spending dictionary
        key = (year, quarter, category_lower)

        if key not in net_spend:
            net_spend[key] = Decimal('0.00')
        
        # Update the net spending for that category and quarter
        net_spend[key] += amount

    total_cashback = Decimal('0.00')
    
    # Calculate cashback based on the net spending
    for (year, quarter, category), amount in net_spend.items():
        if amount <= 0:
            continue  # Ignore non-positive net spending
        
        # Determine the applicable rate
        if category in rates:
            primary_rate, secondary_rate, threshold = rates[category]
            if threshold is not None:  # Has a threshold
                if amount <= Decimal(threshold):
                    cashback_amount = amount * primary_rate
                else:
                    cashback_amount = (Decimal(threshold) * primary_rate) + ((amount - Decimal(threshold)) * secondary_rate)
            else:
                # Default rate for categories without specific thresholds
                cashback_amount = amount * primary_rate
        else:
            # For any other category, default rate is 1%
            cashback_amount = amount * Decimal('0.01')

        total_cashback += cashback_amount
    
    # Truncate to two decimal places and return
    return total_cashback.quantize(Decimal('0.01'))

# Example usage
# print(cashback([(date(2026, 11, 1), "dining", Decimal("100.00")), (date(2026, 11, 2), "grocery", Decimal("50.00")), (date(2026, 11, 3), "fuel", Decimal("20.00"))]))  # Expected: Decimal("4.20")
# print(cashback([(date(2026, 11, 1), "dining", Decimal("2000.00"))]))  # Expected: Decimal("50.00")
# print(cashback([]))  # Expected: Decimal("0.00")
