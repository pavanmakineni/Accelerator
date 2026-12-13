from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    currency = currency.upper()
    currency_decimal_places = {
        'USD': 2,
        'EUR': 2,
        'GBP': 2,
        'INR': 2,
        'JPY': 0,
        'KRW': 0,
        'BHD': 3,
        'KWD': 3
    }
    
    if currency not in currency_decimal_places:
        raise ValueError(f"Unsupported currency: {currency}")

    decimal_places = currency_decimal_places[currency]
    
    # Round the amount to the specified decimal places
    amount = amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)
    
    # Format based on currency decimal places
    if decimal_places == 0:
        formatted_amount = f"{amount:,.0f}"
    else:
        formatted_amount = f"{amount:,.{decimal_places}f}"
    
    # Handle Indian numbering system for INR
    if currency == 'INR':
        whole_part, decimal_part = formatted_amount.split('.')
        
        # Get last three digits
        last_three_digits = whole_part[-3:]
        rest_of_the_digits = whole_part[:-3]
        
        if rest_of_the_digits:
            # Group the rest in pairs
            grouped_digits = []
            while len(rest_of_the_digits) > 2:
                grouped_digits.append(rest_of_the_digits[-2:])
                rest_of_the_digits = rest_of_the_digits[:-2]
            if rest_of_the_digits:
                grouped_digits.append(rest_of_the_digits)
            grouped_digits.reverse()  # Reverse to maintain original order
            formatted_whole_part = ','.join(grouped_digits) + ',' + last_three_digits
        else:
            formatted_whole_part = last_three_digits
        
        if decimal_places > 0:
            formatted_amount = f"{formatted_whole_part}.{decimal_part}"
        else:
            formatted_amount = formatted_whole_part

    # Handle negative amounts
    if amount < 0:
        result = f"-{formatted_amount} {currency}"
    else:
        result = f"{formatted_amount} {currency}"
    
    return result.strip()

# Example usage
if __name__ == "__main__":
    print(format_amount(Decimal("1234.5"), "USD"))  # -> "1,234.50 USD"
    print(format_amount(Decimal("1234.5"), "JPY"))  # -> "1,235 JPY"
    print(format_amount(Decimal("1234567.891"), "INR"))  # -> "12,34,567.89 INR"
