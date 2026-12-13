from decimal import Decimal
from datetime import date

def cashback(transactions: list) -> Decimal:
    # Define cashback rates and limits
    cashback_rates = {
        "dining": (Decimal("0.03"), Decimal("1500.00")),
        "grocery": (Decimal("0.02"), None),
    }
    default_rate = Decimal("0.01")

    # Structure to keep track of net spends per category per quarter
    net_spend = {}

    # Process each transaction
    for transaction_date, category, amount in transactions:
        # Determine the quarter and year
        quarter = (transaction_date.month - 1) // 3 + 1
        year = transaction_date.year
        quarter_key = (year, quarter)
        
        # Initialize the entry for the category if it doesn't exist
        if quarter_key not in net_spend:
            net_spend[quarter_key] = {}
        if category.lower() not in net_spend[quarter_key]:
            net_spend[quarter_key][category.lower()] = Decimal("0.00")
        
        # Update the net spend for the category and quarter
        net_spend[quarter_key][category.lower()] += amount

    total_cashback = Decimal("0.00")

    # Calculate the cashback based on net spends
    for (year, quarter), categories in net_spend.items():
        for category, net_amount in categories.items():
            if net_amount > 0:
                if category in cashback_rates:
                    rate, limit = cashback_rates[category]
                    if limit is not None and net_amount > limit:
                        cashback_amount = limit * rate + (net_amount - limit) * Decimal("0.01")
                    else:
                        cashback_amount = net_amount * rate
                else:
                    cashback_amount = net_amount * default_rate
                
                total_cashback += cashback_amount

    # Truncate to two decimal places
    return total_cashback.quantize(Decimal("0.01"))

# Example usage
if __name__ == "__main__":
    print(cashback([(date(2026, 11, 1), "dining", Decimal("100.00")), 
                     (date(2026, 11, 2), "grocery", Decimal("50.00")), 
                     (date(2026, 11, 3), "fuel", Decimal("20.00"))]))  # -> Decimal("4.20")

    print(cashback([(date(2026, 11, 1), "dining", Decimal("2000.00"))]))  # -> Decimal("50.00")
    
    print(cashback([]))  # -> Decimal("0.00")
