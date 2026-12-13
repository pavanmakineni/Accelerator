from decimal import Decimal

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    # Rule 1: No fee if days late is 0 or less
    if days_late <= 0:
        return Decimal("0.00")
    
    # Rule 2: No fee if minimum payment due is 0 or less
    if min_payment_due <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Rule 3: Check shortfall tolerance
    shortfall = min_payment_due - amount_paid
    if shortfall <= Decimal("1.00") or amount_paid > min_payment_due:
        return Decimal("0.00")
    
    # Rule 4: Determine fee amount
    fee = Decimal("30.00")
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")
    
    # Rule 5: Fee cannot exceed minimum payment due
    if fee > min_payment_due:
        fee = min_payment_due
    
    # Return the fee with two decimal places
    return fee.quantize(Decimal("0.01"))

# Example Test Cases
print(late_fee(Decimal("35.00"), Decimal("0.00"), 5, False))  # Expected: Decimal("30.00")
print(late_fee(Decimal("50.00"), Decimal("0.00"), 5, True))   # Expected: Decimal("41.00")
print(late_fee(Decimal("35.00"), Decimal("35.00"), 5, False)) # Expected: Decimal("0.00")
