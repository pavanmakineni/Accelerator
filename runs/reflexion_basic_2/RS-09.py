from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    balance = opening_balance
    total_fees = Decimal("0.00")
    fees_by_date = {}

    for transaction in transactions:
        txn_date = transaction['date']
        amount = transaction['amount']
        
        # Update the balance with the transaction
        balance += amount
        
        # Only evaluate overdraft for debits (negative amounts)
        if amount < 0:
            # Check current balance is below -$5.00
            if balance < Decimal("-5.00") and abs(amount) >= Decimal("5.00"):
                # Count fees for the date
                if txn_date not in fees_by_date:
                    fees_by_date[txn_date] = 0
                    
                # Only apply fees if we haven't exceeded the limit of 3 fees per day
                if fees_by_date[txn_date] < 3:
                    total_fees += Decimal("35.00")
                    fees_by_date[txn_date] += 1

    return total_fees.quantize(Decimal("0.01"))

# Example usage
if __name__ == "__main__":
    print(overdraft_fees(Decimal("100.00"), [
        {"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, 
        {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, 
        {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, 
        {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}
    ]))  # Should return Decimal("70.00")

    print(overdraft_fees(Decimal("100.00"), [
        {"date": date(2026, 11, 25), "amount": Decimal("40.00")}, 
        {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}
    ]))  # Should return Decimal("0.00")

    print(overdraft_fees(Decimal("0.00"), [
        {"date": date(2026, 11, 25), "amount": Decimal("-5.00")}
    ]))  # Should return Decimal("0.00")
