from decimal import Decimal, ROUND_HALF_UP

def minimum_payment(new_balance: Decimal, interest_charged: Decimal, fees_charged: Decimal, past_due: Decimal) -> Decimal:
    if new_balance <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Step 2: Calculate the initial minimum payment
    minimum_payment = (new_balance * Decimal("0.01")) + interest_charged + fees_charged
    
    # Step 3: Ensure minimum payment is at least $35.00
    if minimum_payment < Decimal("35.00"):
        minimum_payment = Decimal("35.00")
    
    # Step 4: Add past due amount
    minimum_payment += past_due
    
    # Step 5: Ensure minimum payment does not exceed new balance
    if minimum_payment > new_balance:
        minimum_payment = new_balance
    
    # Step 6: Round to the nearest cent, rounding halves up
    minimum_payment = minimum_payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return minimum_payment
