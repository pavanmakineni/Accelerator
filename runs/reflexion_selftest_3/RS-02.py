from decimal import Decimal

def late_fee(min_payment_due: Decimal, amount_paid: Decimal, days_late: int, late_in_prior_6_cycles: bool) -> Decimal:
    if days_late <= 0 or min_payment_due <= 0:
        return Decimal("0.00")

    shortfall = min_payment_due - amount_paid
    if shortfall <= 1:
        return Decimal("0.00")

    fee = Decimal("30.00")
    if late_in_prior_6_cycles:
        fee = Decimal("41.00")

    # Remove the cap at min_payment_due to adhere to the rules properly
    return fee.quantize(Decimal("0.01"))

# Example Test Cases
if __name__ == "__main__":
    print(late_fee(Decimal("35.00"), Decimal("0.00"), 5, False))  # -> Decimal("30.00")
    print(late_fee(Decimal("50.00"), Decimal("0.00"), 5, True))   # -> Decimal("41.00")
    print(late_fee(Decimal("35.00"), Decimal("35.00"), 5, False)) # -> Decimal("0.00")
    print(late_fee(Decimal("40.00"), Decimal("0.00"), 5, True))   # -> Decimal("41.00")
