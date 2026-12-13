from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: If amount is zero or negative, return 0.00
    if amount <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Rule 3: If merchant is in the US, return 0.00
    if merchant_country.upper() == "US":
        return Decimal("0.00")
    
    # Calculate fee based on transaction type
    if is_atm:
        # Rule 5: ATM withdrawal fee calculation
        fee = Decimal("3.00") + (Decimal("0.01") * amount)
    else:
        # Rule 4: Purchase fee calculation
        fee = Decimal("0.03") * amount
        
        # Rule 6: Check for Voyager card tier to apply fee waiver
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")
    
    # Round the fee to two decimal places, rounding halves up
    fee = fee.quantize(Decimal('0.01'), rounding=ROUND_UP)
    
    return fee
