from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal("0.00")
    cap = Decimal("100.00")
    
    for trans_date, amount in transactions:
        if trans_date.year == year and trans_date.month == month and amount < 0:
            absolute_amount = abs(amount)  # Debits are negative
            if absolute_amount % 1 != 0:  # Only process if it's not a whole dollar
                round_up_amount = Decimal(1) - (absolute_amount % 1)
                total_saved += round_up_amount
    
    # Do not exceed the cap of $100.00
    if total_saved > cap:
        total_saved = cap
    
    # Return the result rounded to two decimal places
    return total_saved.quantize(Decimal("0.01"))

# Example usage (uncomment to test)
# print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), 
#                       (date(2026, 11, 3), Decimal("-4.00")), 
#                       (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")

# print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")

# print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
