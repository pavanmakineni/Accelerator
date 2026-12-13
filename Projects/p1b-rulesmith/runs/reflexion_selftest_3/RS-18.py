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
    
    # Round the amount to appropriate decimal places
    decimals = currency_decimals[currency]
    amount = amount.quantize(Decimal(10) ** -decimals, rounding=ROUND_HALF_UP)
    
    # Formatting the amount
    if amount.is_zero():
        formatted_amount = "0" if decimals == 0 else "0.00"
    else:
        negative = amount < 0
        amount_str = str(abs(amount))
        
        if decimals > 0:
            integer_part, fractional_part = amount_str.split('.')
            fractional_part = fractional_part[:decimals]  # truncate to needed decimals
            formatted_amount = f"{integer_part}.{fractional_part}"
        else:
            formatted_amount = str(int(abs(amount)))

        if currency == 'INR':
            # Indian grouping
            if len(formatted_amount) > 1:
                integer_part, fractional_part = formatted_amount.split('.')
                last_three_digits = integer_part[-3:]
                other_digits = integer_part[:-3]
                if other_digits:
                    formatted_amount = ','.join([other_digits[i:i + 2] for i in range(0, len(other_digits), 2)]) + ',' + last_three_digits
                else:
                    formatted_amount = last_three_digits
                if decimals > 0:
                    formatted_amount += f".{fractional_part}"
        else:
            # Standard grouping
            integer_part, fractional_part = formatted_amount.split('.') if '.' in formatted_amount else (formatted_amount, '')
            integer_part = f"{int(integer_part):,}"  # Add commas for thousands
            if decimals > 0:
                fractional_part = fractional_part.ljust(decimals, '0')[:decimals]  # ensure it's fixed length
                formatted_amount = f"{integer_part}.{fractional_part}"
            else:
                formatted_amount = integer_part

    if negative and not amount.is_zero():
        formatted_amount = f"-{formatted_amount}"

    return f"{formatted_amount} {currency}"
