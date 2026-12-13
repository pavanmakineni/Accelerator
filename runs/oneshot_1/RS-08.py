from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= 0:
        return Decimal("0.00")
    
    # Sort tiers by upper_bound, None last
    tiers.sort(key=lambda x: (x[0] is None, x[0]))
    
    total_interest = Decimal("0.00")
    previous_upper_bound = Decimal("0.00")
    
    for upper_bound, rate_percent in tiers:
        rate = Decimal(rate_percent) / Decimal("100")
        
        if upper_bound is None:  # No upper limit, calculate rest of the balance
            total_interest += (balance - previous_upper_bound) * rate
            break
        
        # Only calculate till the upper_bound
        if balance > upper_bound:
            total_interest += (upper_bound - previous_upper_bound) * rate
            previous_upper_bound = upper_bound
        else:  # Balance falls within this tier
            total_interest += (balance - previous_upper_bound) * rate
            break
    
    # Round the total interest to 2 decimal places, rounding halves up
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
