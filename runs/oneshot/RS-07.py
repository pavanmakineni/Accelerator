def validate_iban(iban: str) -> bool:
    # Step 1: Validate input type
    if not isinstance(iban, str):
        return False

    # Step 2: Remove spaces and convert to upper case
    iban = iban.replace(' ', '').upper()

    # Step 3: Validate format using regular expressions
    if not iban.isalnum():
        return False

    # Step 4: Validate country code and length
    country_lengths = {
        'GB': 22,
        'DE': 22,
        'FR': 27,
        'ES': 24,
        'IT': 27,
        'NL': 18,
        'IE': 22,
        'CH': 21,
        'AE': 23,
        'SA': 24
    }
    
    country_code = iban[:2]
    if country_code not in country_lengths or len(iban) != country_lengths[country_code]:
        return False

    # Step 5: Validate digits at position 3 and 4
    if not iban[2:4].isdigit():
        return False

    # Step 6: Rearranging and converting letters to numbers
    rearranged_iban = iban[4:] + iban[:4]
    converted_iban = ''
    
    for char in rearranged_iban:
        if char.isdigit():
            converted_iban += char
        else:
            converted_iban += str(ord(char) - 55)  # A=10, ..., Z=35

    # Step 7: Check mod 97
    try:
        if int(converted_iban) % 97 == 1:
            return True
    except ValueError:
        return False

    return False
