import re

def validate_iban(iban: str) -> bool:
    # Validate input type
    if not isinstance(iban, str):
        return False
    
    # Step 1: Remove spaces and convert to upper case
    iban = iban.replace(' ', '').upper()
    
    # Step 2: Check allowed characters
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False
    
    # Step 3: Validate country code and length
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
    
    # Step 4: Check that positions 3 and 4 are digits
    if not iban[2:4].isdigit():
        return False
    
    # Step 5: Reformat the IBAN for checksum calculation
    reformatted_iban = iban[4:] + iban[:4]
    reformatted_iban = ''.join(str(ord(char) - 55) if char.isalpha() else char for char in reformatted_iban)
    
    # Step 6: Convert to integer and check mod 97
    if int(reformatted_iban) % 97 != 1:
        return False
    
    return True
