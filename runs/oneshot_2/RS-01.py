from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Convert the merchant country code to upper case for case-insensitive comparison
    merchant_country = merchant_country.upper()
    
    # Rule 2: If amount is zero or negative, return zero fee
    if amount <= 0:
        return Decimal("0.00")
    
    # Rule 3: If the merchant country is the US, return zero fee
    if merchant_country == "US":
        return Decimal("0.00")
    
    # Initialize fee variable
    fee = Decimal("0.00")
    
    if is_atm:
        # Rule 5: ATM withdrawals fee calculation
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:
        # Rule 4: Purchases fee calculation
        fee = amount * Decimal("0.03")

        # Rule 6: Check for Voyager tier and apply waiver
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")
    
    # Round the fee to two decimal places, rounding halves up
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    return fee
