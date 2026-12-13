from decimal import Decimal, ROUND_HALF_UP

def minimum_payment(new_balance: Decimal, interest_charged: Decimal, fees_charged: Decimal, past_due: Decimal) -> Decimal:
    if new_balance <= Decimal("0.00"):
        return Decimal("0.00")
    
    base_payment = new_balance * Decimal("0.01") + interest_charged + fees_charged
    
    if base_payment < Decimal("35.00"):
        base_payment = Decimal("35.00")
    
    total_payment = base_payment + past_due
    
    if total_payment > new_balance:
        total_payment = new_balance
    
    # Round to two decimal places, rounding halves up
    total_payment = total_payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return total_payment
