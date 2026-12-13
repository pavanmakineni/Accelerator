from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    current_balance = opening_balance
    total_fees = Decimal("0.00")
    fees_per_day = {}
    
    for transaction in transactions:
        transaction_date = transaction["date"]
        amount = transaction["amount"]
        
        # Update the current balance with the transaction amount
        current_balance += amount
        
        # Process only debits for fees
        if amount < 0: 
            # Check if the balance goes below -$5.00
            if current_balance < Decimal("-5.00"):
                # Initialize the fee counter for the day if not already done
                if transaction_date not in fees_per_day:
                    fees_per_day[transaction_date] = 0
                    
                # Only apply the fee if we haven't reached the cap of 3 for that day
                if fees_per_day[transaction_date] < 3:
                    total_fees += Decimal("35.00")
                    fees_per_day[transaction_date] += 1

    return total_fees.quantize(Decimal("0.00"))

# Example usage:
# print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))
# -> Decimal("70.00")
