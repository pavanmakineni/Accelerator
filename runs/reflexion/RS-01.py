from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Check for zero or negative amounts
    if amount <= Decimal('0.00'):
        return Decimal('0.00')
    
    # Convert merchant_country to upper case for case-insensitive comparison
    merchant_country = merchant_country.upper()
    
    # If merchant is in USA
    if merchant_country == "US":
        return Decimal('0.00')
    
    # Calculate fee based on transaction type
    if is_atm:
        # ATM Withdrawal: flat $3.00 + 1% of amount
        fee = Decimal('3.00') + (amount * Decimal('0.01'))
    else:
        # Purchase: 3% of amount
        fee = amount * Decimal('0.03')
        # Check for Voyager tier to waive fee
        if card_tier.lower() == "voyager":
            fee = Decimal('0.00')
    
    # Round the fee to two decimal places, rounding halves up
    fee = fee.quantize(Decimal('0.01'), rounding=ROUND_UP)
    
    return fee
