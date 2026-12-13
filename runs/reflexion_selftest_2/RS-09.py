from decimal import Decimal
from datetime import date
from collections import defaultdict

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    total_fees = Decimal("0.00")
    current_balance = opening_balance
    fees_per_day = defaultdict(int)
    
    for transaction in transactions:
        transaction_date = transaction["date"]
        transaction_amount = transaction["amount"]
        
        # Update current balance with the transaction
        current_balance += transaction_amount
        
        # Check for overdraft fees after debits
        if transaction_amount < 0:  # It's a debit
            if current_balance < Decimal("-5.00") and abs(transaction_amount) >= Decimal("5.00"):
                if fees_per_day[transaction_date] < 3:  # Check daily limit for fees
                    total_fees += Decimal("35.00")
                    fees_per_day[transaction_date] += 1
    
    return total_fees.quantize(Decimal("0.00"))

# Example test cases
print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))
# -> Decimal("70.00")

print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))
# -> Decimal("0.00")

print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))
# -> Decimal("0.00")
