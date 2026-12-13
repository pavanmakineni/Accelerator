from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal("0.00")
    cap = Decimal("100.00")
    
    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate the amount to save (the round-up amount)
            amount_abs = abs(amount)
            rounded_up = (amount_abs.to_integral_value() + 1) - amount_abs

            # Only save if there's a round-up amount
            if rounded_up > 0:
                total_saved += rounded_up
            
            # Cap the total saved at $100.00
            if total_saved > cap:
                total_saved = cap

    return total_saved.quantize(Decimal('0.01'))

# Example usage
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), 
                           (date(2026, 11, 3), Decimal("-4.00")), 
                           (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")

    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")

    print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
