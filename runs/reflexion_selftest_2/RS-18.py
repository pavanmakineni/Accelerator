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

    decimal_places = currency_decimals[currency]
    
    # Round the amount to the specified decimal places
    amount = amount.quantize(Decimal('1.' + '0' * decimal_places), rounding=ROUND_HALF_UP)

    # Handle negative amounts
    is_negative = amount < 0
    if is_negative:
        amount = -amount

    # Convert the amount to string for formatting
    if decimal_places > 0:
        amount_str = f"{amount:,.{decimal_places}f}"
    else:
        amount_str = f"{amount:,.0f}"

    # Special case for INR formatting
    if currency == 'INR':
        whole_part, decimal_part = str(amount).split('.')
        last_three = whole_part[-3:]  # last three digits
        rest = whole_part[:-3]  # the rest of the digits
        if rest:
            grouped = ','.join([rest[i:i + 2] for i in range(0, len(rest), 2)])
            amount_str = f"{grouped},{last_three}"  # Indian grouping applied
        else:
            amount_str = last_three

        if decimal_places > 0:
            amount_str += f".{decimal_part}"

    final_result = f"{amount_str} {currency}"

    # Preserve the negative sign if necessary and handle zero case
    if is_negative and amount != 0:
        final_result = f"-{final_result}"
    elif amount == 0:
        final_result = f"0.{'0' * decimal_places} {currency}"

    return final_result
