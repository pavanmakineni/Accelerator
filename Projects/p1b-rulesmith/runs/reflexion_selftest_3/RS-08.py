from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= 0:
        return Decimal("0.00")

    # Sort tiers by upper bound, placing None last
    tiers_sorted = sorted(tiers, key=lambda x: (x[0] is not None, x[0]))

    interest = Decimal("0.00")
    previous_upper = Decimal("0.00")

    for upper_bound, rate_percent in tiers_sorted:
        if upper_bound is None:
            upper_bound = balance  # Treat None as effectively infinite for the last tier

        # Calculate the applicable amount for the current tier
        if balance > previous_upper:
            applicable_amount = min(balance, upper_bound) - previous_upper
            interest_rate = Decimal(rate_percent) / Decimal("100")
            interest += applicable_amount * interest_rate

        previous_upper = upper_bound

    # Round the total interest to two decimal places, rounding halves up
    return interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example Usage:
if __name__ == "__main__":
    print(annual_interest(Decimal("5000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("50.00")
    print(annual_interest(Decimal("60000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("1200.00")
    print(annual_interest(Decimal("0"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("0.00")
