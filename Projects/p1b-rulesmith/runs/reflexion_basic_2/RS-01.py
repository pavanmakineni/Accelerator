from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: If amount is zero or negative, return 0.00
    if amount <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Rule 3: If the merchant country is the US, return 0.00
    if merchant_country.lower() == "us":
        return Decimal("0.00")
    
    # Initialize fee variable
    fee = Decimal("0.00")
    
    if is_atm:
        # Rule 5: ATM withdrawals have a flat fee of $3.00 plus 1% of amount
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:
        # Rule 4: Purchases have a fee of 3% of the amount
        fee = amount * Decimal("0.03")
        
        # Rule 6: If card tier is 'Voyager', no fee on purchases
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")
    
    # Round the fee to two decimal places, rounding halves up (away from zero)
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    return fee
