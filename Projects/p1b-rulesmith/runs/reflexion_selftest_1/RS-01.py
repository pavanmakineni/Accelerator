from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Ensure the amount is rounded to 2 decimal places
    amount = amount.quantize(Decimal("0.01"), rounding=ROUND_UP)

    # Rule 2: Check for zero or negative amount
    if amount <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Rule 3: Check if merchant country is "US"
    if merchant_country.lower() == "us":
        return Decimal("0.00")
    
    # Calculate the fee based on card type and usage
    if is_atm:
        # Rule 5: ATM withdrawal fee calculation
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:
        # Rule 4: Purchase fee calculation
        fee = amount * Decimal("0.03")
        # Rule 6: Voyager tier exemption for purchases
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")

    # Round the fee to 2 decimal places, rounding up for halves
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    
    return fee
