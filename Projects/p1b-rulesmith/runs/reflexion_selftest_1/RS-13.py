from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_savings = Decimal("0.00")
    cap_savings = Decimal("100.00")
    
    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate the round-up savings
            debit_amount = -amount  # Since amount is negative for debits
            if debit_amount % 1 != 0:  # Only consider if not a whole dollar
                savings = Decimal('1.00') - (debit_amount % 1)
                total_savings += savings

    # Cap the total savings at 100.00
    if total_savings > cap_savings:
        total_savings = cap_savings

    return total_savings.quantize(Decimal("0.01"))

# Example test cases
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), (date(2026, 11, 3), Decimal("-4.00")), (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")
    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")
    print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
