from decimal import Decimal, ROUND_HALF_UP

def cd_early_withdrawal_penalty(principal: Decimal, annual_rate_percent: str, term_months: int, months_held: int) -> Decimal:
    # If the CD has matured, there is no penalty
    if months_held >= term_months:
        return Decimal("0.00")
    
    # Convert the annual rate from string to Decimal
    annual_rate = Decimal(annual_rate_percent)
    
    # Determine the number of days for the penalty based on the term
    if term_months < 12:
        days = 90
    elif term_months <= 36:
        days = 180
    else:
        days = 365
    
    # Calculate the penalty
    penalty = principal * (annual_rate / Decimal("100")) * (Decimal(days) / Decimal("365"))
    
    # Round the penalty to cents (two decimal places), rounding halves up
    penalty = penalty.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return penalty

# Test examples
if __name__ == "__main__":
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 12, 3))  # -> Decimal("197.26")
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 6, 2))   # -> Decimal("98.63")
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 12, 12)) # -> Decimal("0.00")
