from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    total_fees = Decimal("0.00")
    daily_fees = {}
    current_balance = opening_balance

    for transaction in transactions:
        transaction_date = transaction["date"]
        transaction_amount = transaction["amount"]

        # Update current balance with the transaction
        current_balance += transaction_amount

        # If this is a debit, check for overdraft fees
        if transaction_amount < Decimal("0.00"):
            if current_balance < Decimal("-5.00") and abs(transaction_amount) >= Decimal("5.00"):
                # Check how many fees have already been charged today
                fee_count = daily_fees.get(transaction_date, 0)
                
                if fee_count < 3:  # limit to 3 fees per day
                    total_fees += Decimal("35.00")
                    daily_fees[transaction_date] = fee_count + 1
    
    return total_fees.quantize(Decimal("0.01"))

# Example usage
if __name__ == "__main__":
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))
    print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))
