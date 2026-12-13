from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    currency = currency.upper()
    currency_decimals = {
        'USD': 2,
        'EUR': 2,
        'GBP': 2,
        'INR': 2,
        'JPY': 0,
        'KRW': 0,
        'BHD': 3,
        'KWD': 3
    }

    if currency not in currency_decimals:
        raise ValueError(f"Unsupported currency: {currency}")

    decimals = currency_decimals[currency]
    # Round the amount
    rounded_amount = amount.quantize(Decimal('1.' + '0' * decimals), rounding=ROUND_HALF_UP)

    # Determine the sign and absolute value
    if rounded_amount == 0:
        sign = ""
        absolute_amount = abs(rounded_amount)
    else:
        sign = "-" if rounded_amount < 0 else ""
        absolute_amount = abs(rounded_amount)

    # Format the amount based on the currency
    if currency == 'INR':
        # Indian grouping
        whole_part, decimal_part = f"{absolute_amount:.{decimals}f}".split('.')
        whole_part = f"{int(whole_part):,}".replace(",", "X").replace("X", ",", 1)  # Group last 3 and next groups of 2
        formatted_amount = whole_part
    else:
        # Standard grouping
        formatted_amount = f"{absolute_amount:,.{decimals}f}" if decimals > 0 else f"{int(absolute_amount):,}"

    # Combine with currency
    formatted_amount = f"{sign}{formatted_amount} {currency}"
    
    return formatted_amount
