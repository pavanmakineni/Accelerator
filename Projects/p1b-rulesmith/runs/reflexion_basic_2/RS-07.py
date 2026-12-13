import re

def validate_iban(iban: str) -> bool:
    # Check if the input is a string
    if not isinstance(iban, str):
        return False
    
    # Remove spaces and convert to upper case
    iban = iban.replace(' ', '').upper()
    
    # Check for valid characters
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False

    # Define country codes and their lengths
    country_lengths = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24,
        'IT': 27, 'NL': 18, 'IE': 22, 'CH': 21,
        'AE': 23, 'SA': 24
    }

    # Validate the country code and length
    country_code = iban[:2]
    if country_code not in country_lengths:
        return False
    if len(iban) != country_lengths[country_code]:
        return False

    # Check that characters 3 and 4 are digits
    if not iban[2:4].isdigit():
        return False

    # Rearrange the IBAN and convert letters to numbers
    rearranged = iban[4:] + iban[:4]
    numeric_iban = ''
    
    for char in rearranged:
        if char.isdigit():
            numeric_iban += char
        else:
            numeric_value = ord(char) - ord('A') + 10
            numeric_iban += str(numeric_value)

    # Validate using mod 97
    if int(numeric_iban) % 97 == 1:
        return True
    
    return False
