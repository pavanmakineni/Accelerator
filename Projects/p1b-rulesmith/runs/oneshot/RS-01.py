from decimal import Decimal, ROUND_HALF_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Ensure the amount is a valid Decimal and apply business rules
    if amount <= Decimal("0.00"):
        return Decimal("0.00")
    
    if merchant_country.strip().lower() == "us":
        return Decimal("0.00")
    
    if is_atm:
        # Fee calculation for ATM withdrawals
        fee = Decimal("3.00") + (Decimal("0.01") * amount)
    else:
        # Fee calculation for purchases
        fee = (Decimal("0.03") * amount)
        # Waiver for Voyager tier
        if card_tier.strip().lower() == "voyager":
            fee = Decimal("0.00")
    
    # Round the fee to cents, with halves rounded away from zero
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return fee
