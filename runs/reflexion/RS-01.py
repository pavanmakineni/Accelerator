from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Return 0.00 for zero or negative amounts
    if amount <= Decimal('0.00'):
        return Decimal("0.00")
    
    # Return 0.00 if the merchant country is US
    if merchant_country.lower() == "us":
        return Decimal("0.00")

    fee = Decimal("0.00")

    # Calculate fees based on whether it's an ATM withdrawal or purchase
    if is_atm:
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:
        fee = amount * Decimal("0.03")
        # No fee for Voyager tier on purchases
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")

    # Round the fee to two decimal places, with halves rounded up
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    
    return fee
