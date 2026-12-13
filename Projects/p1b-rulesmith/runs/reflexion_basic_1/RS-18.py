from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    # Define supported currencies and their decimal places
    currency_info = {
        'usd': 2,
        'eur': 2,
        'gbp': 2,
        'inr': 2,
        'jpy': 0,
        'krw': 0,
        'bhd': 3,
        'kwd': 3,
    }

    # Normalize currency code to lower case
    normalized_currency = currency.lower()

    # Check if the currency is supported
    if normalized_currency not in currency_info:
        raise ValueError(f"Unsupported currency: {currency}")

    # Get decimal places for the specified currency
    decimal_places = currency_info[normalized_currency]

    # Round the amount
    amount = amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)

    # Determine if the amount is negative
    is_negative = amount < 0
    if is_negative and amount == 0:
        # Don't display negative sign for zero
        is_negative = False
    
    # Format the amount as a string
    if decimal_places > 0:
        # Format with decimal point
        formatted_amount = f"{abs(amount):,.{decimal_places}f}"
    else:
        # Format without decimal point
        formatted_amount = f"{abs(amount):,.0f}"

    # Handle Indian numbering system for INR
    if normalized_currency == 'inr':
        # Split the amount into the integer and decimal part
        parts = formatted_amount.split('.')
        main_part = parts[0]  # before the decimal point
        
        # Handle Indian grouping
        if len(main_part) > 3:
            last_three = main_part[-3:]  # Last three digits
            leading = main_part[:-3]  # All but the last three
            
            # Group leading part in pairs of two
            grouped = []
            while len(leading) > 2:
                grouped.append(leading[-2:])  # Take the last 2 digits
                leading = leading[:-2]  # Remove the last 2 digits
            if leading:
                grouped.append(leading)  # Append the remaining leading digits

            grouped.reverse()  # Reverse the list to maintain the right order
            formatted_amount = ','.join(grouped) + ',' + last_three
        else:
            formatted_amount = main_part  # No grouping needed for <1000

        # Append decimal part if exists
        if len(parts) > 1:
            formatted_amount += f".{parts[1]}"

    # Add the currency code
    result = f"{'-' if is_negative else ''}{formatted_amount} {currency.upper()}"

    return result

# Example usage
if __name__ == "__main__":
    print(format_amount(Decimal("1234.5"), "USD"))  # -> "1,234.50 USD"
    print(format_amount(Decimal("1234.5"), "JPY"))  # -> "1,235 JPY"
    print(format_amount(Decimal("1234567.891"), "INR"))  # -> "12,34,567.89 INR"
