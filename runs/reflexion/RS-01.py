from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: Zero or negative amount
    if amount <= Decimal('0.00'):
        return Decimal('0.00')
    
    # Rule 3: Merchant country is US
    if merchant_country.lower() == 'us':
        return Decimal('0.00')
    
    # Initialize fee variable
    fee = Decimal('0.00')
    
    # Determine fee based on transaction type
    if is_atm:
        fee = Decimal('3.00') + (amount * Decimal('0.01'))
    else:
        if card_tier.lower() == 'voyager':
            fee = Decimal('0.00')
        else:
            fee = amount * Decimal('0.03')
    
    # Round the fee to 2 decimal places, rounding halves up (away from zero)
    fee = fee.quantize(Decimal('0.01'), rounding=ROUND_UP)
    return fee
