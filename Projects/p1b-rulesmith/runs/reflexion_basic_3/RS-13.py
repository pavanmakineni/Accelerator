from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal('0.00')
    
    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate how much to save
            whole_dollar_amount = -amount.to_integral_value()  # Get the next whole dollar amount
            difference = whole_dollar_amount + 1 - amount  # Calculate how much to save
            
            if difference > 0:
                # Cap the savings at $100.00
                if total_saved + difference > Decimal('100.00'):
                    difference = Decimal('100.00') - total_saved  
                total_saved += difference
    
    return total_saved.quantize(Decimal('0.01'))

# Example calls to verify functionality
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), 
                          (date(2026, 11, 3), Decimal("-4.00")),
                          (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")

    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")

    print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
