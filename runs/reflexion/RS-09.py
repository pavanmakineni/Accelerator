from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    current_balance = opening_balance
    total_fees = Decimal("0.00")
    fees_today = 0
    last_fee_date = None
    
    for transaction in transactions:
        transaction_date = transaction["date"]
        amount = transaction["amount"]
        
        # Apply transaction
        current_balance += amount
        
        # Check if the transaction is a debit
        if amount < 0:
            # Check for overdraft fees
            if current_balance < Decimal("-5.00") and abs(amount) >= Decimal("5.00"):
                if last_fee_date != transaction_date:
                    fees_today = 0  # Reset fee count for a new day
                    last_fee_date = transaction_date
                
                # Apply fee if we haven't reached the max for today
                if fees_today < 3:
                    total_fees += Decimal("35.00")
                    fees_today += 1
    
    return total_fees.quantize(Decimal("0.01"))

# Example usage
if __name__ == "__main__":
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))  # -> Decimal("70.00")
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))  # -> Decimal("0.00")
    print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))  # -> Decimal("0.00")
