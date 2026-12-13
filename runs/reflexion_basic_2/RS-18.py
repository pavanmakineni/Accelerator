from decimal import Decimal, ROUND_HALF_UP

def format_amount(amount: Decimal, currency: str) -> str:
    currency = currency.upper()
    
    # Define currency formats and decimal places
    currency_formats = {
        "USD": 2,
        "EUR": 2,
        "GBP": 2,
        "INR": 2,
        "JPY": 0,
        "KRW": 0,
        "BHD": 3,
        "KWD": 3
    }
    
    if currency not in currency_formats:
        raise ValueError(f"Unsupported currency: {currency}")

    decimal_places = currency_formats[currency]

    # Round the amount with half-up rounding
    amount = amount.quantize(Decimal(f'1.{"0" * decimal_places}'), rounding=ROUND_HALF_UP)

    # Handle zero case
    if amount == 0:
        return f"0.00 {currency}" if decimal_places > 0 else f"0 {currency}"
    
    # Determine the sign and absolute value
    if amount < 0:
        sign = "-"
        amount = -amount
    else:
        sign = ""

    # Format the amount based on currency decimal places
    if decimal_places == 0:
        formatted_amount = f"{int(amount):,} {currency}"
    else:
        if currency == "INR":
            whole_part, fractional_part = divmod(amount, 1)
            whole_part_str = f"{int(whole_part):,}"
            fractional_str = str(amount).split(".")[1][:decimal_places]
            
            # Split whole part for Indian formatting
            whole_part_str = str(int(whole_part))
            last_three = whole_part_str[-3:]  # Last three digits
            rest = whole_part_str[:-3]  # Remaining part

            if rest:
                # Group into pairs for the rest of the digits
                grouped = [rest[max(0, i):i + 2] for i in range(len(rest) % 2, len(rest), 2)]
                whole_part_str = ','.join(grouped) + ',' + last_three
            else:
                whole_part_str = last_three

            formatted_amount = f"{whole_part_str}.{fractional_str} {currency}"
        else:
            formatted_amount = f"{amount:,.{decimal_places}f} {currency}"
    
    return sign + formatted_amount

# Example Usage
if __name__ == "__main__":
    print(format_amount(Decimal("1234.5"), "USD"))  # "1,234.50 USD"
    print(format_amount(Decimal("1234.5"), "JPY"))  # "1,235 JPY"
    print(format_amount(Decimal("1234567.891"), "INR"))  # "12,34,567.89 INR"
