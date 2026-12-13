from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= Decimal("0"):
        return Decimal("0.00")
    
    # Sort tiers by upper bound; None last
    tiers.sort(key=lambda x: (x[0] is None, x[0]))

    interest = Decimal("0.00")
    previous_upper = Decimal("0.00")

    for upper_bound, rate_percent in tiers:
        if upper_bound is not None and balance <= previous_upper:
            break

        if upper_bound is not None:
            applicable_upper = min(balance, upper_bound)
        else:
            applicable_upper = balance
        
        if applicable_upper > previous_upper:
            rate = Decimal(rate_percent) / Decimal("100")
            interest += (applicable_upper - previous_upper) * rate
        
        previous_upper = applicable_upper

    # Round the total interest to 2 decimal places, rounding halves up
    return interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example usage (you can uncomment these lines to test the function)
# print(annual_interest(Decimal("5000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")])) # -> Decimal("50.00")
# print(annual_interest(Decimal("60000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")])) # -> Decimal("1200.00")
# print(annual_interest(Decimal("0"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")])) # -> Decimal("0.00")
