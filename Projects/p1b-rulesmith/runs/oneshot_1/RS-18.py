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
    amount = amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)

    # Check if the amount is negative
    is_negative = amount < 0
    if is_negative:
        amount = -amount
    
    # Convert the amount to string
    if decimal_places > 0:
        amount_str = f"{amount:.{decimal_places}f}"
    else:
        amount_str = f"{int(amount)}"

    # Formatting
    if currency == 'INR':
        # Indian grouping
        whole_part, fractional_part = amount_str.split('.')
        if decimal_places > 0:
            formatted_amount = f"{int(whole_part):,}"
            formatted_amount += f".{fractional_part}"
        else:
            formatted_amount = f"{int(whole_part):,}"
        formatted_amount = formatted_amount[:-3] + ',' + formatted_amount[-3:] if len(formatted_amount) > 3 else formatted_amount
    else:
        # Standard grouping
        whole_part, fractional_part = amount_str.split('.')
        formatted_amount = f"{int(whole_part):,}"
        if decimal_places > 0:
            formatted_amount += f".{fractional_part}"

    # Final output
    if is_negative and amount != 0:
        result = f"-{formatted_amount} {currency}"
    elif amount == 0:
        result = f"0.{'0' * decimal_places} {currency}"
    else:
        result = f"{formatted_amount} {currency}"

    return result
