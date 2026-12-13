from decimal import Decimal, ROUND_UP

def foreign_transaction_fee(amount: Decimal, card_tier: str, is_atm: bool, merchant_country: str) -> Decimal:
    # Rule 2: Return 0.00 for non-positive amounts
    if amount <= Decimal('0.00'):
        return Decimal('0.00')

    # Rule 3: Check if the merchant country is US
    if merchant_country.lower() == "us":
        return Decimal('0.00')

    # Calculate the fee based on whether it's an ATM withdrawal or a purchase
    if is_atm:
        # Rule 5: ATM transactions fee
        fee = Decimal('3.00') + (amount * Decimal('0.01'))
    else:
        # Rule 4: Purchase fee
        fee = amount * Decimal('0.03')
        # Rule 6: Waive fee for Voyager card tier
        if card_tier.lower() == "voyager":
            fee = Decimal('0.00')

    # Round the fee to two decimal places (Rule 7)
    return fee.quantize(Decimal('0.01'), rounding=ROUND_UP)
