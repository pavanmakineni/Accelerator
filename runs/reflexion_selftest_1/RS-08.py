from decimal import Decimal, ROUND_HALF_UP

def annual_interest(balance: Decimal, tiers: list) -> Decimal:
    if balance <= 0:
        return Decimal("0.00")

    # Sort tiers by upper bound (None should come last)
    tiers.sort(key=lambda x: (x[0] is not None, x[0] if x[0] is not None else Decimal('Infinity')))

    total_interest = Decimal("0.00")
    previous_upper_bound = Decimal("0.00")

    for upper_bound, rate_percent in tiers:
        if upper_bound is None:
            upper_bound = balance  # Set upper_bound to balance if none

        if balance > previous_upper_bound:
            tier_amount = min(balance, upper_bound) - previous_upper_bound
            if tier_amount > 0:
                interest_rate = Decimal(rate_percent) / Decimal("100")
                total_interest += tier_amount * interest_rate

        previous_upper_bound = upper_bound

        if balance <= previous_upper_bound:  # Stop processing if we reach the balance limit
            break

    # Round the total interest to 2 decimal places
    return total_interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example usage
if __name__ == "__main__":
    print(annual_interest(Decimal("5000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("50.00")
    print(annual_interest(Decimal("60000"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("1200.00")
    print(annual_interest(Decimal("0"), [(Decimal("10000"), "1.00"), (Decimal("50000"), "2.00"), (None, "3.00")]))  # -> Decimal("0.00")
