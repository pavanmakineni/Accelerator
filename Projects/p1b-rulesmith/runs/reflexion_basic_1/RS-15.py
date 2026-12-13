from decimal import Decimal, ROUND_DOWN
from datetime import date
from collections import defaultdict

def cashback(transactions: list) -> Decimal:
    # Set the cashback rates
    cashback_rates = {
        'dining': (Decimal("0.03"), Decimal("1500.00"), Decimal("0.01")),
        'grocery': (Decimal("0.02"), Decimal("Infinity"), Decimal("0.00")),
    }
    default_rate = (Decimal("0.01"), Decimal("Infinity"), Decimal("0.00"))
    
    # Store the net spend for each category and quarter
    net_spend = defaultdict(Decimal)

    for transaction in transactions:
        transaction_date, category, amount = transaction
        quarter = (transaction_date.month - 1) // 3 + 1
        year = transaction_date.year
        period = (year, quarter)

        # Normalize category name for case insensitivity
        category_lower = category.lower()

        # Accumulate net spending (purchases minus refunds)
        net_spend[(period, category_lower)] += amount

    total_cashback = Decimal("0.00")
    
    for (period, category), amount in net_spend.items():
        if amount > 0:
            rate_info = cashback_rates.get(category, default_rate)
            primary_rate, cap, secondary_rate = rate_info

            # Calculate cashback for the primary category limit
            if amount <= cap:
                cashback = amount * primary_rate
            else:
                cashback = cap * primary_rate + (amount - cap) * secondary_rate

            total_cashback += cashback

    # Truncate to two decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    
    return total_cashback
