from decimal import Decimal
from datetime import date

def round_up_total(transactions: list, year: int, month: int) -> Decimal:
    total_savings = Decimal('0.00')
    cap = Decimal('100.00')
    
    for transaction_date, amount in transactions:
        if transaction_date.year == year and transaction_date.month == month and amount < 0:
            # Calculate rounding up to the next whole dollar
            rounded_up = Decimal(-amount).to_integral_value(rounding='UP')
            savings = rounded_up + amount  # savings is the difference between rounded up and the original amount
            
            if savings > 0:
                total_savings += savings
            
            # Cap the total savings at $100.00
            if total_savings >= cap:
                return cap.quantize(Decimal('0.01'))

    return total_savings.quantize(Decimal('0.01'))
