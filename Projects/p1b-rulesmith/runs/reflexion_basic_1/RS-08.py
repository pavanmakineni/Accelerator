from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= Decimal("0"):
        return Decimal("0.00")
    
    # Sort tiers by upper_bound, None should be last
    tiers = sorted(tiers, key=lambda x: (x[0] is None, x[0]))

    total_interest = Decimal("0.00")
    previous_upper_bound = Decimal("0.00")

    for upper_bound, rate_percent in tiers:
        if upper_bound is None or balance > previous_upper_bound:
            current_upper_bound = upper_bound if upper_bound is not None else balance
            current_slice = min(current_upper_bound, balance) - previous_upper_bound
            rate = Decimal(rate_percent) / Decimal("100")
            total_interest += current_slice * rate
            previous_upper_bound = current_upper_bound
        else:
            break

    # Round total interest to two decimal places, rounding half up
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
