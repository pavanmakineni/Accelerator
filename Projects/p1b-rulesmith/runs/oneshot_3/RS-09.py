from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    total_fees = Decimal("0.00")
    current_balance = opening_balance
    fees_per_day = {}

    for transaction in transactions:
        transaction_date = transaction["date"]
        transaction_amount = transaction["amount"]
        
        # Update balance with transaction
        current_balance += transaction_amount
        
        if transaction_amount < 0:  # Only apply fees on debits
            if current_balance < Decimal("-5.00"):
                # Check for the fees count for the day
                fees_count = fees_per_day.get(transaction_date, 0)
                if fees_count < 3:  # Only allow up to 3 fees per day
                    total_fees += Decimal("35.00")
                    fees_per_day[transaction_date] = fees_count + 1

    return total_fees.quantize(Decimal("0.01"))
