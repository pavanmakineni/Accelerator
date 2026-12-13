from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= Decimal("0"):
        return Decimal("0.00")
    
    # Sort tiers by upper_bound, with None last
    tiers.sort(key=lambda x: (x[0] is not None, x[0]))
    
    total_interest = Decimal("0.00")
    last_upper_bound = Decimal("0.00")
    
    for upper_bound, rate_percent in tiers:
        if upper_bound is None:  # No upper limit, set it to balance
            upper_bound = balance
            
        # Calculate the amount that falls into this tier
        amount_in_tier = min(balance, upper_bound) - last_upper_bound
        
        if amount_in_tier > 0:
            # Calculate interest for the amount in this tier
            rate = Decimal(rate_percent) / Decimal("100")
            total_interest += amount_in_tier * rate
        
        # Update last_upper_bound to the current upper_bound
        last_upper_bound = upper_bound
        
        # If the last upper bound has reached or exceeded the balance, break
        if last_upper_bound >= balance:
            break
    
    # Round total interest to two decimal places, rounding halves up
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
