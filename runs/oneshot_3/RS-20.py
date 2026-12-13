from decimal import Decimal, ROUND_HALF_UP

def cd_early_withdrawal_penalty(principal: Decimal, annual_rate_percent: str, term_months: int, months_held: int) -> Decimal:
    # Check if the CD has matured
    if months_held >= term_months:
        return Decimal("0.00")

    # Convert annual rate from string to Decimal
    rate = Decimal(annual_rate_percent)

    # Determine the number of days for the penalty based on term_months
    if term_months < 12:
        days = 90
    elif 12 <= term_months <= 36:
        days = 180
    else:
        days = 365

    # Calculate the penalty
    penalty = principal * rate / Decimal("100") * Decimal(days) / Decimal("365")

    # Round the result to two decimal places, rounding halves up
    penalty = penalty.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return penalty
