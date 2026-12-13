from decimal import Decimal

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    # Rule 1: No fee if days late is 0 or less
    if days_late <= 0:
        return Decimal("0.00")
    
    # Rule 2: No fee if min payment due is 0 or less
    if min_payment_due <= 0:
        return Decimal("0.00")
    
    # Rule 3: Calculate shortfall
    shortfall = min_payment_due - amount_paid
    
    # Rule 4: No fee if paying more than min or if shortfall is $1.00 or less
    if amount_paid > min_payment_due or shortfall <= Decimal("1.00"):
        return Decimal("0.00")
    
    # Rule 4: Determine the fee based on previous late payments
    fee = Decimal("30.00")
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")
    
    # Rule 5: The fee cannot exceed the min payment due
    fee = min(fee, min_payment_due)
    
    # Return the calculated fee formatted to two decimal places
    return fee.quantize(Decimal("0.00"))

# Example usage
if __name__ == "__main__":
    print(late_fee(Decimal("35.00"), Decimal("0.00"), 5, False))  # -> Decimal("30.00")
    print(late_fee(Decimal("50.00"), Decimal("0.00"), 5, True))   # -> Decimal("41.00")
    print(late_fee(Decimal("35.00"), Decimal("35.00"), 5, False)) # -> Decimal("0.00")
