from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_saved = Decimal("0.00")
    cap = Decimal("100.00")
    
    for transaction_date, amount in transactions:
        # Filter transactions by year and month and only consider debits (negative amounts)
        if (transaction_date.year == year and transaction_date.month == month) and amount < 0:
            debit = -amount  # Convert to positive for calculations
            if debit % 1 != 0:  # Check if the debit is not a whole dollar
                # Calculate the amount to save (rounding up to the next whole dollar)
                save_amount = Decimal(1) - (debit - int(debit))  # Rounding up logic
                total_saved += save_amount
            
            # Cap the total saved at $100.00
            if total_saved > cap:
                total_saved = cap
                break  # No need to continue if we've reached the cap

    return total_saved.quantize(Decimal("0.01"))  # Ensure the result has 2 decimal places

# Example usage
if __name__ == "__main__":
    print(round_up_total([(date(2026, 11, 2), Decimal("-3.25")), (date(2026, 11, 3), Decimal("-4.00")), (date(2026, 11, 4), Decimal("-0.01"))], 2026, 11))  # -> Decimal("1.74")
    print(round_up_total([(date(2026, 11, 2), Decimal("20.00"))], 2026, 11))  # -> Decimal("0.00")
    print(round_up_total([], 2026, 11))  # -> Decimal("0.00")
