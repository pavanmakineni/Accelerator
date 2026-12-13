from decimal import Decimal, ROUND_HALF_UP
from typing import List, Tuple

def annual_interest(balance: Decimal, tiers: List[Tuple[Decimal, str]]) -> Decimal:
    if balance <= 0:
        return Decimal("0.00")
    
    # Sort tiers by upper_bound, with None last
    sorted_tiers = sorted(tiers, key=lambda x: (x[0] is None, x[0]))

    total_interest = Decimal("0.00")
    previous_upper = Decimal("0.00")

    for upper_bound, rate_percent in sorted_tiers:
        if upper_bound is None:
            upper_bound = balance  # Treat None as no upper limit for remaining balance

        if balance > previous_upper:
            slice_upper = min(balance, upper_bound)
            slice_amount = slice_upper - previous_upper
            rate = Decimal(rate_percent) / Decimal("100")
            total_interest += slice_amount * rate
        
        previous_upper = upper_bound
        if balance <= upper_bound:
            break

    # Round to two decimal places
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example test cases
if __name__ == "__main__":
    print(annual_interest(Decimal("5000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("50.00")
    print(annual_interest(Decimal("60000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("1200.00")
    print(annual_interest(Decimal("0"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("0.00")
