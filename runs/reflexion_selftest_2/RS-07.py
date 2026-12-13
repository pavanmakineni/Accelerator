import re

def validate_iban(iban: str) -> bool:
    # Step 1: Check if the input is a string
    if not isinstance(iban, str):
        return False
    
    # Step 2: Remove spaces and convert to upper case
    iban = iban.replace(' ', '').upper()
    
    # Step 3: Check for valid characters
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False
    
    # Step 4: Check country code and length
    country_lengths = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24,
        'IT': 27, 'NL': 18, 'IE': 22, 'CH': 21,
        'AE': 23, 'SA': 24
    }
    
    country_code = iban[:2]
    if country_code not in country_lengths or len(iban) != country_lengths[country_code]:
        return False

    # Step 5: Check digits 3 and 4
    if not iban[2:4].isdigit():
        return False
    
    # Step 6: Rearrange IBAN and replace letters with numbers
    rearanged_iban = iban[4:] + iban[:4]
    iban_numeric = ''
    
    for char in rearanged_iban:
        if char.isdigit():
            iban_numeric += char
        else:
            iban_numeric += str(ord(char) - 55)  # A=10, B=11, ..., Z=35
    
    # Step 7: Validate using modulo 97
    if int(iban_numeric) % 97 == 1:
        return True
    
    return False
