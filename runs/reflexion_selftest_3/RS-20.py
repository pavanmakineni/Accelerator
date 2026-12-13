from decimal import Decimal, ROUND_HALF_UP

def cd_early_withdrawal_penalty(principal: Decimal, annual_rate_percent: str, term_months: int, months_held: int) -> Decimal:
    if months_held >= term_months:
        return Decimal("0.00")
    
    annual_rate = Decimal(annual_rate_percent)
    
    # Determine the number of days for the penalty based on the term
    if term_months < 12:
        penalty_days = 90
    elif 12 <= term_months <= 36:
        penalty_days = 180
    else:  # term_months > 36
        penalty_days = 365
    
    # Calculate the penalty
    penalty = principal * annual_rate / Decimal("100") * Decimal(penalty_days) / Decimal("365")
    
    # Round to cents (2 decimal places), rounding up in case of .005 and above
    penalty = penalty.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return penalty
