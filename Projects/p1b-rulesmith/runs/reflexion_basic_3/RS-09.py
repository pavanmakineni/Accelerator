from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    total_fees = Decimal("0.00")
    current_balance = opening_balance
    daily_fees_count = {}
    
    for transaction in transactions:
        transaction_date = transaction["date"]
        amount = transaction["amount"]
        
        # Update balance
        current_balance += amount
        
        # Check for overdraft fees after a debit
        if amount < 0:
            # Only consider overdraft fees for debits above -$5.00 and absolute debits larger than $5.00
            if current_balance < Decimal("-5.00") and abs(amount) >= Decimal("5.00"):
                # Initialize daily fee count if not already present
                if transaction_date not in daily_fees_count:
                    daily_fees_count[transaction_date] = 0
                
                # Check if we can apply a fee for this transaction
                if daily_fees_count[transaction_date] < 3:
                    total_fees += Decimal("35.00")
                    daily_fees_count[transaction_date] += 1
    
    return total_fees.quantize(Decimal("0.01"))

# Example usage
print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))  # -> Decimal("70.00")
print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))  # -> Decimal("0.00")
print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))  # -> Decimal("0.00")
