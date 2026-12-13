from decimal import Decimal
from datetime import date
from collections import defaultdict

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    balance = opening_balance
    total_fees = Decimal("0.00")
    fees_per_day = defaultdict(int)
    
    # Loop through each transaction
    for transaction in transactions:
        transaction_date = transaction["date"]
        amount = transaction["amount"]
        
        # Update the balance with the transaction
        balance += amount
        
        # Only check for fees on debit transactions
        if amount < 0:
            # Check if the balance is below -$5.00 after the debit
            if balance < Decimal("-5.00") and abs(amount) >= Decimal("5.00"):
                # Check if we have added fees for this day already
                if fees_per_day[transaction_date] < 3:
                    # Apply the fee
                    total_fees += Decimal("35.00")
                    fees_per_day[transaction_date] += 1

    # Return total fees with two decimal places
    return total_fees.quantize(Decimal('0.01'))

# Example tests
print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))  # -> Decimal("70.00")
print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))  # -> Decimal("0.00")
print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))  # -> Decimal("0.00")
