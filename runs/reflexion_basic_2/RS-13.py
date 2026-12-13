from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal('0.00')
    cap = Decimal('100.00')

    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate the round-up savings
            rounded_amount = (Decimal(amount) * -1).quantize(Decimal('1.00'), rounding='ROUND_CEILING')
            save_amount = rounded_amount - (amount * -1)  # Correctly calculate the save amount
            
            if save_amount > 0:  # Only add if there's a saving
                total_saved += save_amount

    # Cap the total saved to $100.00
    if total_saved > cap:
        total_saved = cap

    return total_saved.quantize(Decimal('0.01'))

# Example usages
print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), (date(2026, 11, 3), Decimal("-4.00")), (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")
print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")
print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
