from decimal import Decimal, ROUND_DOWN

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    # Rule 1: No fee if days late is 0 or less
    if days_late <= 0:
        return Decimal("0.00")
    
    # Rule 2: No fee if minimum payment due is 0 or less
    if min_payment_due <= 0:
        return Decimal("0.00")
    
    # Calculate shortfall
    shortfall = min_payment_due - amount_paid

    # Rule 3: No fee if the shortfall is $1.00 or less or if amount paid is more than minimum
    if shortfall <= Decimal("1.00") or amount_paid > min_payment_due:
        return Decimal("0.00")

    # Determine late fee amount based on rules
    fee = Decimal("30.00")
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")
    
    # Rule 5: Fee cannot be higher than minimum payment due
    fee = min(fee, min_payment_due)
    
    # Return the fee rounded to two decimal places
    return fee.quantize(Decimal("0.01"), rounding=ROUND_DOWN)
