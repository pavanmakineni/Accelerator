from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Handle case where amount is zero or negative
    if amount <= Decimal("0.00"):
        return Decimal("0.00")
    
    # Check if merchant country is US (case insensitive)
    if merchant_country.lower() == "us":
        return Decimal("0.00")
    
    # Calculate fee based on transaction type
    if is_atm:
        # ATM withdrawal: flat $3 + 1% of amount
        fee = Decimal("3.00") + (amount * Decimal("0.01"))
    else:
        # Purchase: 3% of amount; Voyager tier pays no fee
        if card_tier.lower() == "voyager":
            fee = Decimal("0.00")
        else:
            fee = amount * Decimal("0.03")
    
    # Round the fee to 2 decimal places with halves rounding up
    fee = fee.quantize(Decimal("0.01"), rounding=ROUND_UP)
    return fee

# Example usage (uncomment for testing):
# print(foreign_transaction_fee(Decimal("100.00"), "classic", False, "FR"))  # Should return Decimal("3.00")
# print(foreign_transaction_fee(Decimal("100.00"), "classic", False, "US"))  # Should return Decimal("0.00")
# print(foreign_transaction_fee(Decimal("200.00"), "classic", True, "MX"))   # Should return Decimal("5.00")
