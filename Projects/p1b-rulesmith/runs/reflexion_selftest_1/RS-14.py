from decimal import Decimal, ROUND_HALF_UP

def minimum_payment(new_balance: Decimal, interest_charged: Decimal, fees_charged: Decimal, past_due: Decimal) -> Decimal:
    # Rule 1: If new_balance is zero or negative, return 0.00
    if new_balance <= Decimal('0.00'):
        return Decimal('0.00')

    # Rule 2: Calculate initial minimum payment
    base_payment = (new_balance * Decimal('0.01')) + interest_charged + fees_charged

    # Rule 3: Ensure minimum payment is at least $35.00
    min_payment = max(base_payment, Decimal('35.00'))

    # Rule 4: Add past_due to the minimum payment
    total_payment = min_payment + past_due

    # Rule 5: The minimum payment can never exceed the new_balance
    final_payment = min(total_payment, new_balance)

    # Rule 6: Round to cents, rounding up for halves
    rounded_payment = final_payment.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return rounded_payment
