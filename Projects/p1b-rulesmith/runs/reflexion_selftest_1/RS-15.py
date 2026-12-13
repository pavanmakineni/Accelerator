from decimal import Decimal, ROUND_DOWN
from datetime import date

def cashback(transactions: list) -> Decimal:
    # Dictionary to hold the net spending for each category per quarter
    quarters_spending = {}

    # Define quarter mappings
    def get_quarter(dt: date):
        year = dt.year
        if 1 <= dt.month <= 3:
            return (year, 1)
        elif 4 <= dt.month <= 6:
            return (year, 2)
        elif 7 <= dt.month <= 9:
            return (year, 3)
        elif 10 <= dt.month <= 12:
            return (year, 4)

    # Process each transaction
    for trans_date, category, amount in transactions:
        quarter = get_quarter(trans_date)
        category = category.lower()

        if quarter not in quarters_spending:
            quarters_spending[quarter] = {}

        if category not in quarters_spending[quarter]:
            quarters_spending[quarter][category] = Decimal('0.00')

        quarters_spending[quarter][category] += amount

    total_cashback = Decimal('0.00')

    # Calculate cashback for each category per quarter
    for quarter, categories in quarters_spending.items():
        for category, net_amount in categories.items():
            if net_amount <= 0:
                continue  # No cashback for zero or negative net spending

            if category == 'dining':
                # Handle dining category with different rates
                if net_amount <= Decimal('1500.00'):
                    cashback_amount = net_amount * Decimal('0.03')
                else:
                    cashback_amount = (Decimal('1500.00') * Decimal('0.03') + 
                                       (net_amount - Decimal('1500.00')) * Decimal('0.01'))
            elif category == 'grocery':
                cashback_amount = net_amount * Decimal('0.02')
            else:
                cashback_amount = net_amount * Decimal('0.01')

            total_cashback += cashback_amount

    # Round down to 2 decimal places
    total_cashback = total_cashback.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    return total_cashback

# Example tests
if __name__ == "__main__":
    print(cashback([(date(2026, 11, 1), "dining", Decimal("100.00")), 
                     (date(2026, 11, 2), "grocery", Decimal("50.00")), 
                     (date(2026, 11, 3), "fuel", Decimal("20.00"))]))  # -> Decimal("4.20")

    print(cashback([(date(2026, 11, 1), "dining", Decimal("2000.00"))]))  # -> Decimal("50.00")

    print(cashback([]))  # -> Decimal("0.00")
