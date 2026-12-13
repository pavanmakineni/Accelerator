from decimal import Decimal, ROUND_DOWN
from datetime import date
from collections import defaultdict

def cashback(transactions: list) -> Decimal:
    # Initialize a nested dictionary to hold cumulative amounts per category per quarter
    quarterly_spending = defaultdict(lambda: defaultdict(Decimal))

    for transaction in transactions:
        trans_date, category, amount = transaction
        # Calculate the quarter in the form "YYYY-Q"
        quarter = f"{trans_date.year}-Q{(trans_date.month - 1) // 3 + 1}"
        # Accumulate spending per category per quarter
        quarterly_spending[quarter][category.lower()] += amount

    total_cashback = Decimal('0.00')

    # Define cashback rates
    rates = {
        'dining': (Decimal('0.03'), Decimal('1500.00')),
        'grocery': (Decimal('0.02'), None),
        'default': (Decimal('0.01'), None)
    }

    for quarter, categories in quarterly_spending.items():
        for category, net_amount in categories.items():
            if net_amount > 0:
                # Determine applicable rate and cap
                if category in rates:
                    rate, cap = rates[category]
                else:
                    rate, cap = rates['default']

                if cap is not None:
                    # Calculate cashback
                    if net_amount <= cap:
                        cashback_amount = net_amount * rate
                    else:
                        cashback_amount = (cap * rate) + ((net_amount - cap) * rates['default'][0])
                else:
                    cashback_amount = net_amount * rate
                
                total_cashback += cashback_amount

    # Truncate to two decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    return total_cashback
