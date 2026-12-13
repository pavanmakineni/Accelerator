from decimal import Decimal, ROUND_DOWN
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    current_balance = opening_balance
    total_fees = Decimal("0.00")
    fees_per_day = {}
    
    for transaction in transactions:
        transaction_date = transaction["date"]
        transaction_amount = transaction["amount"]
        
        # Update balance with transaction
        current_balance += transaction_amount
        
        # Check if it's a debit
        if transaction_amount < Decimal("0.00"):
            # Only check for fees if it's an applicable debit
            if abs(transaction_amount) >= Decimal("5.00") and current_balance < Decimal("-5.00"):
                # Increment the count of fees for the day
                fees_per_day[transaction_date] = fees_per_day.get(transaction_date, 0) + 1
                
                # Only add a fee if there are less than 3 fees already applied today
                if fees_per_day[transaction_date] <= 3:
                    total_fees += Decimal("35.00")

    # Return the total fees rounded to 2 decimal places
    return total_fees.quantize(Decimal("0.01"), rounding=ROUND_DOWN)

# Example usage
if __name__ == "__main__":
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))
    # -> Decimal("70.00")

    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))
    # -> Decimal("0.00")

    print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))
    # -> Decimal("0.00")
