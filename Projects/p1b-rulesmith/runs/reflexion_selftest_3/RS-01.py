from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: If amount is zero or negative, return 0.00
    if amount <= 0:
        return Decimal("0.00")
    
    # Rule 3: If merchant_country is "US", return 0.00
    if merchant_country.upper() == "US":
        return Decimal("0.00")
    
    # Initialize fee
    fee = Decimal("0.00")

    # Rule 4: Fee for purchases (is_atm is False)
    if not is_atm:
        # Rule 6: Voyager tier pays no fee on purchases
        if card_tier.lower() == "voyager":
            return Decimal("0.00")
        else:
            fee = amount * Decimal("0.03")  # 3% of amount
    else:
        # Rule 5: ATM withdrawals
        fee = Decimal("3.00") + (amount * Decimal("0.01"))  # $3.00 + 1% of amount
    
    # Round fee to two decimal places, rounding halves up
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    
    return fee
