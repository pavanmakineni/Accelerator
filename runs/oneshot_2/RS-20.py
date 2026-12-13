from decimal import Decimal, ROUND_HALF_UP

def cd_early_withdrawal_penalty(principal: Decimal, annual_rate_percent: str, term_months: int, months_held: int) -> Decimal:
    # Check if the CD has matured
    if months_held >= term_months:
        return Decimal("0.00")
    
    # Convert annual_rate_percent string to Decimal
    annual_rate = Decimal(annual_rate_percent)
    
    # Determine the days for the penalty based on the term
    if term_months < 12:
        days = 90
    elif 12 <= term_months <= 36:
        days = 180
    else:
        days = 365
    
    # Calculate the penalty
    penalty = (principal * annual_rate / Decimal("100") * Decimal(days) / Decimal("365"))
    
    # Round to cents, halves up
    penalty = penalty.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return penalty
