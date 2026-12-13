from decimal import Decimal
from datetime import date
from collections import defaultdict

def cashback(transactions: list) -> Decimal:
    # Initialize a nested dictionary to track net spending per quarter and category
    quarterly_spending = defaultdict(lambda: defaultdict(Decimal))

    # Iterate through transactions to accumulate spending
    for trans_date, category, amount in transactions:
        # Determine the quarter based on the month
        quarter = (trans_date.month - 1) // 3 + 1
        year_quarter = (trans_date.year, quarter)

        # Accumulate net spending for the category and quarter
        quarterly_spending[year_quarter][category.lower()] += amount

    total_cashback = Decimal("0.00")

    # Calculate cashback per category and quarter
    for (year, quarter), categories in quarterly_spending.items():
        for category, net_amount in categories.items():
            if net_amount > 0:  # Only consider positive net amounts
                if category == 'dining':
                    if net_amount <= Decimal("1500.00"):
                        total_cashback += net_amount * Decimal("0.03")
                    else:
                        total_cashback += (Decimal("1500.00") * Decimal("0.03")) + ((net_amount - Decimal("1500.00")) * Decimal("0.01"))
                elif category == 'grocery':
                    total_cashback += net_amount * Decimal("0.02")
                else:
                    total_cashback += net_amount * Decimal("0.01")
    
    # Truncate the total cashback to two decimal places
    return total_cashback.quantize(Decimal('0.01'), rounding='ROUND_DOWN')

# Sample tests
print(cashback([(date(2026, 11, 1), "dining", Decimal("100.00")), 
                 (date(2026, 11, 2), "grocery", Decimal("50.00")), 
                 (date(2026, 11, 3), "fuel", Decimal("20.00"))]))  # -> Decimal("4.20")

print(cashback([(date(2026, 11, 1), "dining", Decimal("2000.00"))]))  # -> Decimal("50.00")

print(cashback([]))  # -> Decimal("0.00")

print(cashback([(date(2026, 2, 1), "dining", Decimal("1499.99"))]))  # -> Decimal('44.99')
