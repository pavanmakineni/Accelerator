from decimal import Decimal, ROUND_HALF_UP

def minimum_payment(new_balance: Decimal, interest_charged: Decimal, fees_charged: Decimal, past_due: Decimal) -> Decimal:
    # Rule 1
    if new_balance <= 0:
        return Decimal("0.00")

    # Rule 2
    base_payment = new_balance * Decimal("0.01") + interest_charged + fees_charged

    # Rule 3
    if base_payment < Decimal("35.00"):
        base_payment = Decimal("35.00")

    # Rule 4
    total_payment = base_payment + past_due

    # Rule 5
    if total_payment > new_balance:
        total_payment = new_balance

    # Rule 6: Round to the nearest cent, rounding halves up
    return total_payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Example test cases
if __name__ == "__main__":
    print(minimum_payment(Decimal("1000.00"), Decimal("10.00"), Decimal("0.00"), Decimal("0.00")))  # -> Decimal("35.00")
    print(minimum_payment(Decimal("5000.00"), Decimal("60.00"), Decimal("40.00"), Decimal("0.00")))  # -> Decimal("150.00")
    print(minimum_payment(Decimal("20.00"), Decimal("0.00"), Decimal("0.00"), Decimal("0.00")))      # -> Decimal("20.00")
