from decimal import Decimal, ROUND_HALF_UP

def cd_early_withdrawal_penalty(principal: Decimal, annual_rate_percent: str, term_months: int, months_held: int) -> Decimal:
    if months_held >= term_months:
        return Decimal("0.00")

    annual_rate = Decimal(annual_rate_percent)
    
    if term_months < 12:
        days = 90
    elif 12 <= term_months <= 36:
        days = 180
    else:
        days = 365

    penalty = principal * (annual_rate / Decimal("100")) * (days / Decimal("365"))
    
    # Round penalty to the nearest cent, rounding halves up
    rounded_penalty = penalty.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return rounded_penalty

# Example Test Cases
if __name__ == "__main__":
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 12, 3))  # -> Decimal("197.26")
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 6, 2))   # -> Decimal("98.63")
    print(cd_early_withdrawal_penalty(Decimal("10000"), "4.00", 12, 12)) # -> Decimal("0.00")
