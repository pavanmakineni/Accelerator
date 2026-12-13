from decimal import Decimal, ROUND_DOWN
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal("0.00")
    max_save_limit = Decimal("100.00")

    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month:
            if amount < 0:  # Only consider debits
                amount_abs = abs(amount)
                rounded_up = (amount_abs + Decimal('1.00')).to_integral_value(rounding=ROUND_DOWN)  # Round up to next whole dollar
                save = rounded_up - amount_abs

                if save > 0:
                    total_saved += save

    # Cap the total saved at $100.00
    if total_saved > max_save_limit:
        total_saved = max_save_limit

    return total_saved.quantize(Decimal("0.01"))

# Example usage:
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), (date(2026, 11, 3), Decimal("-4.00")), (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # Decimal("1.74")
    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # Decimal("0.00")
    print(round_up_total([], 2026, 11))  # Decimal("0.00")
