from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Case insensitive check for the merchant country
    if amount <= 0 or merchant_country.lower() == "us":
        return Decimal("0.00")
    
    if is_atm:
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:  # is_atm is False, meaning it's a purchase
        if card_tier.lower() == "voyager":
            return Decimal("0.00")  # Voyager cards pay no fee on purchases
        fee = amount * Decimal("0.03")
    
    # Round the fee to the next cent (0.01)
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    
    return fee
