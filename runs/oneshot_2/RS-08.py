from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    # Edge case for zero or negative balance
    if balance <= 0:
        return Decimal("0.00")
    
    # Sort tiers by upper bound, with None (no upper limit) last
    tiers.sort(key=lambda x: (x[0] is None, x[0]))

    total_interest = Decimal("0.00")
    previous_upper_bound = Decimal("0.00")

    for upper_bound, rate_percent in tiers:
        if upper_bound is None or balance > previous_upper_bound:
            current_upper_bound = upper_bound if upper_bound is not None else balance
            if current_upper_bound > balance:
                current_upper_bound = balance
            
            rate = Decimal(rate_percent) / Decimal("100")
            amount_in_this_slice = current_upper_bound - previous_upper_bound
            interest_for_this_slice = amount_in_this_slice * rate
            total_interest += interest_for_this_slice
            
            previous_upper_bound = current_upper_bound

    # Round the total interest to two decimal places, rounding half up
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example cases for testing
print(annual_interest(Decimal("5000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("50.00")
print(annual_interest(Decimal("60000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("1200.00")
print(annual_interest(Decimal("0"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("0.00")
