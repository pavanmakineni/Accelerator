from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Ensure all inputs are valid types
    if not isinstance(amount, Decimal) or not isinstance(card_tier, str) or not isinstance(is_atm, bool) or not isinstance(merchant_country, str):
        raise ValueError("Invalid input types")

    # Check if amount is zero or negative
    if amount <= Decimal("0.00"):
        return Decimal("0.00")

    # Normalize merchant_country to case-insensitive
    merchant_country = merchant_country.upper()

    # If merchant is in the US
    if merchant_country == "US":
        return Decimal("0.00")

    # Calculate fee
    if is_atm:
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:  # If it's a purchase
        if card_tier.lower() == "voyager":
            return Decimal("0.00")  # No fee for Voyager tier on purchases
        fee = amount * Decimal("0.03")

    # Round the fee to two decimal places, rounding up on halves
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)

    return fee
