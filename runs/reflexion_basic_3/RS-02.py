from decimal import Decimal

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    # Rule 1: Check if days late are 0 or less
    if days_late <= 0:
        return Decimal("0.00")
    
    # Rule 2: Check if minimum payment due is 0 or less
    if min_payment_due <= 0:
        return Decimal("0.00")
    
    # Calculate the shortfall
    shortfall = min_payment_due - amount_paid
    
    # Rule 3: Tolerance rule for shortfall of $1.00 or less
    if shortfall <= Decimal("1.00") or amount_paid > min_payment_due:
        return Decimal("0.00")
    
    # Determine the late fee amount
    fee = Decimal("30.00")
    
    # Rule 4: Increase fee if late in prior cycles
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")
    
    # Rule 5: The fee cannot exceed min_payment_due
    if fee > min_payment_due:
        fee = min_payment_due
    
    # Return the fee rounded to two decimal places
    return fee.quantize(Decimal("0.01"))
