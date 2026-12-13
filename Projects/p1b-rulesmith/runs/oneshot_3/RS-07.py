import re

def validate_iban(iban: str) -> bool:
    # Check if the input is a string
    if not isinstance(iban, str):
        return False

    # Step 1: Remove spaces and convert to upper case
    iban = iban.replace(" ", "").upper()

    # Step 2: Check for valid characters (A-Z, 0-9)
    if not re.match(r'^[A-Z0-9]+$', iban):
        return False

    # Step 3: Check country code and length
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

    # Step 4: Check if characters 3 and 4 are digits (check digits)
    if not iban[2:4].isdigit():
        return False

    # Step 5: Rearrange and convert letters to digits
    rearranged_iban = iban[4:] + iban[:4]
    numeric_iban = ''

    for char in rearranged_iban:
        if char.isdigit():
            numeric_iban += char
        else:
            numeric_iban += str(ord(char) - ord('A') + 10)

    # Check if the integer mod 97 equals 1
    if int(numeric_iban) % 97 != 1:
        return False

    return True

# Example usage (uncomment for testing):
# print(validate_iban("GB82 WEST 1234 5698 7654 32"))  # Should return True
# print(validate_iban("GB82 WEST 1234 5698 7654 33"))  # Should return False
# print(validate_iban("DE89 3704 0044 0532 0130 00"))  # Should return True
