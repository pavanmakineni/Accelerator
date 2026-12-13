from decimal import Decimal
from datetime import date

def overdraft_fees(opening_balance: Decimal, transactions: list) -> Decimal:
    total_fees = Decimal("0.00")
    daily_fees = {}
    current_balance = opening_balance

    for transaction in transactions:
        trans_date = transaction["date"]
        trans_amount = transaction["amount"]
        
        # Update balance with transaction amount
        current_balance += trans_amount
        
        if trans_amount < 0:  # if it's a debit
            if abs(trans_amount) >= Decimal("5.00") and current_balance < Decimal("-5.00"):
                # Count fees for the day
                if trans_date not in daily_fees:
                    daily_fees[trans_date] = 0
                    
                if daily_fees[trans_date] < 3:
                    total_fees += Decimal("35.00")
                    daily_fees[trans_date] += 1

    # Return the total fees formatted to 2 decimal places
    return total_fees.quantize(Decimal("0.01"))

# Example usage
if __name__ == "__main__":
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-50.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-60.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-2.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-10.00")}]))  # -> Decimal("70.00")
    print(overdraft_fees(Decimal("100.00"), [{"date": date(2026, 11, 25), "amount": Decimal("40.00")}, {"date": date(2026, 11, 25), "amount": Decimal("-20.00")}]))  # -> Decimal("0.00")
    print(overdraft_fees(Decimal("0.00"), [{"date": date(2026, 11, 25), "amount": Decimal("-5.00")}]))  # -> Decimal("0.00")
