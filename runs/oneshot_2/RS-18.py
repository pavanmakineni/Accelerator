from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    # Define currency details and validate input currency
    currencies = {
        'usd': (2, 'USD'),
        'eur': (2, 'EUR'),
        'gbp': (2, 'GBP'),
        'inr': (2, 'INR'),
        'jpy': (0, 'JPY'),
        'krw': (0, 'KRW'),
        'bhd': (3, 'BHD'),
        'kwd': (3, 'KWD')
    }
    
    currency_key = currency.lower()
    
    if currency_key not in currencies:
        raise ValueError(f"Unsupported currency: {currency}")
    
    decimal_places, currency_code = currencies[currency_key]
    
    # Round the amount to the specified decimal places, using ROUND_HALF_UP
    amount = amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)

    if amount == 0:
        return f"0.{'0' * decimal_places} {currency_code}" if decimal_places > 0 else f"0 {currency_code}"
    
    # Format the number with appropriate grouping
    if decimal_places > 0:
        integer_part, decimal_part = divmod(abs(amount), 1)
        decimal_str = str(int(decimal_part * (10 ** decimal_places))).zfill(decimal_places)
        
        if currency_key == 'inr':
            formatted_integer = format_inr(integer_part)
        else:
            formatted_integer = format_standard(integer_part)
        
        return f"{'-' if amount < 0 else ''}{formatted_integer}.{decimal_str} {currency_code}"
    else:
        formatted_integer = format_standard(abs(amount))
        return f"{'-' if amount < 0 else ''}{formatted_integer} {currency_code}"

def format_standard(number) -> str:
    return f"{int(number):,}"

def format_inr(number) -> str:
    number = str(int(number))
    if len(number) <= 3:
        return number
    else:
        last_three = number[-3:]
        other_digits = number[:-3]
        return ",".join([other_digits[-(i + 2):-(i)] for i in range(0, len(other_digits), 2)][::-1] + [last_three])

# Example usages (uncomment to test):
# print(format_amount(Decimal("1234.5"), "USD"))  # -> "1,234.50 USD"
# print(format_amount(Decimal("1234.5"), "JPY"))  # -> "1,235 JPY"
# print(format_amount(Decimal("1234567.891"), "INR"))  # -> "12,34,567.89 INR"
