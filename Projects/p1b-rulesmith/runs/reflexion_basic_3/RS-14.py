from decimal import Decimal, ROUND_HALF_UP

def minimum_payment(new_balance: Decimal, interest_charged: Decimal, fees_charged: Decimal, past_due: Decimal) -> Decimal:
    # Rule 1: If new_balance is zero or negative, the minimum payment is $0.00
    if new_balance <= Decimal("0.00"):
        return Decimal("0.00")

    # Rule 2: Start with 1% of new_balance, plus interest_charged, plus fees_charged
    payment = (new_balance * Decimal("0.01")) + interest_charged + fees_charged

    # Rule 3: If less than $35.00, use $35.00
    if payment < Decimal("35.00"):
        payment = Decimal("35.00")

    # Rule 4: Add past_due
    payment += past_due

    # Rule 5: The minimum payment can never be more than new_balance
    if payment > new_balance:
        payment = new_balance

    # Rule 6: Round once at the end to cents, halves up
    payment = payment.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return payment
