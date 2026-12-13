from decimal import Decimal

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    # Rule 1
    if days_late <= 0:
        return Decimal("0.00")
    
    # Rule 2
    if min_payment_due <= 0:
        return Decimal("0.00")
    
    # Rule 3
    shortfall = min_payment_due - amount_paid
    if shortfall <= Decimal("1.00") or amount_paid > min_payment_due:
        return Decimal("0.00")
    
    # Rule 4
    fee = Decimal("30.00")
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")
    
    # Rule 5
    if fee > min_payment_due:
        fee = min_payment_due
    
    # Return fee rounded to two decimal places
    return fee.quantize(Decimal('0.00'))

# Example usages
if __name__ == "__main__":
    print(late_fee(Decimal("35.00"), Decimal("0.00"), 5, False))  # Should return Decimal("30.00")
    print(late_fee(Decimal("50.00"), Decimal("0.00"), 5, True))   # Should return Decimal("41.00")
    print(late_fee(Decimal("35.00"), Decimal("35.00"), 5, False)) # Should return Decimal("0.00")
