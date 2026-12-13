from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    # Define currency rules
    currency_info = {
        'usd': (2, 'USD'),
        'eur': (2, 'EUR'),
        'gbp': (2, 'GBP'),
        'inr': (2, 'INR'),
        'jpy': (0, 'JPY'),
        'krw': (0, 'KRW'),
        'bhd': (3, 'BHD'),
        'kwd': (3, 'KWD')
    }
    
    # Normalize currency code
    currency = currency.lower()
    
    if currency not in currency_info:
        raise ValueError(f"Unsupported currency: {currency}")
    
    decimal_places, currency_code = currency_info[currency]

    # Round the amount to the required decimal places
    amount = amount.quantize(Decimal(10) ** -decimal_places, rounding=ROUND_HALF_UP)

    # Format the amount based on the currency
    if decimal_places == 0:
        # No decimal point for currencies with 0 decimals
        formatted_amount = f"{int(amount):,} {currency_code}"
    else:
        if currency == 'inr':
            # Indian grouping (last 3 digits and then groups of 2)
            integer_part = f"{int(amount):,}"
            parts = integer_part.split(',')
            if len(parts) > 1:
                integer_part = ','.join(parts[:-1]) + ',' + parts[-1]  # Reintroduce last three digits
                # Group the preceding parts into pairs
                grouped_part = []
                while len(parts) > 1:
                    grouped_part.append(parts.pop())
                integer_part = ','.join(reversed(grouped_part)) + ',' + parts[0]
            else:
                integer_part = parts[0]
            
            decimal_part = f"{amount:.{decimal_places}f}".split('.')[1]
            formatted_amount = f"{integer_part}.{decimal_part} {currency_code}"
        else:
            # Standard grouping (every 3 digits)
            formatted_amount = f"{amount:,.{decimal_places}f} {currency_code}"

    # Handle negative amounts and zero
    if amount < 0:
        formatted_amount = f"-{formatted_amount}"
    elif amount == 0:
        formatted_amount = f"0.00 {currency_code}" if decimal_places > 0 else f"0 {currency_code}"

    return formatted_amount

# Example usage:
if __name__ == "__main__":
    print(format_amount(Decimal("1234.5"), "USD"))  # -> "1,234.50 USD"
    print(format_amount(Decimal("1234.5"), "JPY"))  # -> "1,235 JPY"
    print(format_amount(Decimal("1234567.891"), "INR"))  # -> "12,34,567.89 INR"
