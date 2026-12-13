import re

def validate_iban(iban: str) -> bool:
    if not isinstance(iban, str):
        return False
    
    # Step 1: Remove spaces and convert to upper case
    iban = iban.replace(" ", "").upper()
    
    # Step 2: Check for valid characters (A-Z, 0-9)
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False
    
    # Step 3: Validate country code and length
    country_lengths = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24, 'IT': 27,
        'NL': 18, 'IE': 22, 'CH': 21, 'AE': 23, 'SA': 24
    }
    
    country_code = iban[:2]
    if country_code not in country_lengths or len(iban) != country_lengths[country_code]:
        return False
    
    # Step 4: Check digits at positions 3 and 4
    if not iban[2:4].isdigit():
        return False
    
    # Step 5: Rearranging and replacing letters with digits
    rearranged = iban[4:] + iban[:4]
    rearranged_digits = ''
    
    for char in rearranged:
        if char.isdigit():
            rearranged_digits += char
        else:
            rearranged_digits += str(ord(char) - 55)  # A=10 (ord('A')=65)
    
    # Convert to int and check mod 97
    try:
        if int(rearranged_digits) % 97 == 1:
            return True
    except ValueError:
        return False

    return False
