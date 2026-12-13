from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal('0.00')
    cap = Decimal('100.00')

    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate the round-up savings
            debit_amount = abs(amount)
            whole_dollars = debit_amount.to_integral_value()
            if debit_amount != whole_dollars:
                round_up_amount = Decimal('1.00') - (debit_amount - whole_dollars)
                total_saved += round_up_amount

    # Cap the savings at $100
    total_saved = min(total_saved, cap)
    
    return total_saved.quantize(Decimal('0.01'))

# Example usage
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), (date(2026, 11, 3), Decimal("-4.00")), (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")
    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")
    print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
    print(round_up_total([(date(2026, 11, 2), Decimal("10.00")), (date(2026, 11, 3), Decimal("-2.50"))], 2026, 11))  # -> Decimal("0.50")
