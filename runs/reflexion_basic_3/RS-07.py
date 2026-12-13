import re

def validate_iban(iban: str) -> bool:
    # Step 1: Check if the input is a string
    if not isinstance(iban, str):
        return False
    
    # Step 2: Remove spaces and convert to upper case
    iban = iban.replace(" ", "").upper()
    
    # Step 3: Validate characters
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False

    # Step 4: Country code and length checks
    country_lengths = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24,
        'IT': 27, 'NL': 18, 'IE': 22, 'CH': 21,
        'AE': 23, 'SA': 24
    }
    
    country_code = iban[:2]
    if country_code not in country_lengths or len(iban) != country_lengths[country_code]:
        return False

    # Step 5: Check digits
    if not iban[2:4].isdigit():
        return False

    # Step 6: Rearranging and conversion
    rearranged = iban[4:] + iban[:4]
    numeric_iban = ''
    
    for char in rearranged:
        if char.isdigit():
            numeric_iban += char
        else:
            numeric_value = ord(char) - ord('A') + 10
            numeric_iban += str(numeric_value)
    
    # Step 7: Validate using mod 97
    if int(numeric_iban) % 97 != 1:
        return False
    
    return True
