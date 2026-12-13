from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= 0:
        return Decimal("0.00")
    
    # Sort tiers by upper_bound, with None last
    sorted_tiers = sorted(tiers, key=lambda x: (x[0] is None, x[0]))

    total_interest = Decimal("0.00")
    previous_upper_bound = Decimal("0.00")
    
    for upper_bound, rate_percent in sorted_tiers:
        if upper_bound is not None and balance > upper_bound:
            amount = upper_bound - previous_upper_bound
            total_interest += amount * Decimal(rate_percent) / Decimal("100")
            previous_upper_bound = upper_bound
        elif upper_bound is None:
            amount = balance - previous_upper_bound
            total_interest += amount * Decimal(rate_percent) / Decimal("100")
            break
        else:
            amount = balance - previous_upper_bound
            total_interest += amount * Decimal(rate_percent) / Decimal("100")
            break

    # Round to nearest cent, halves up
    return total_interest.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
