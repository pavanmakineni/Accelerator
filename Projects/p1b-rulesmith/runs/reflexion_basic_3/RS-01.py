from decimal import Decimal, ROUND_HALF_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: Transaction amount is zero or negative
    if amount <= Decimal('0.00'):
        return Decimal('0.00')

    # Rule 3: Merchant country is US
    if merchant_country.lower() == 'us':
        return Decimal('0.00')

    # Calculate fee
    fee = Decimal('0.00')
    
    if is_atm:
        # Rule 5: ATM withdrawals
        fee = Decimal('3.00') + (amount * Decimal('0.01'))
    else:
        # Rule 4: Purchases
        if card_tier.lower() != 'voyager':
            fee = amount * Decimal('0.03')

    # Round the fee to two decimal places, rounding halves up (away from zero)
    fee = fee.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return fee
