def validate_iban(iban: str) -> bool:
    # Step 1: Validate input type and remove spaces, convert to uppercase
    if not isinstance(iban, str):
        return False
    
    iban = iban.replace(' ', '').upper()
    
    # Step 2: Check for invalid characters (only A-Z and 0-9 are allowed)
    if not all(char.isalnum() for char in iban):
        return False

    # Step 3: Validate country code and length
    country_lengths = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24,
        'IT': 27, 'NL': 18, 'IE': 22, 'CH': 21,
        'AE': 23, 'SA': 24
    }
    
    country_code = iban[0:2]
    if country_code not in country_lengths or len(iban) != country_lengths[country_code]:
        return False

    # Step 4: Check the format of the check digits
    if not iban[2:4].isdigit():
        return False

    # Step 5: Rearrange and convert letters to numbers
    rearranged_iban = iban[4:] + iban[:4]
    converted_iban = ''
    
    for char in rearranged_iban:
        if char.isdigit():
            converted_iban += char
        else:
            converted_iban += str(ord(char) - ord('A') + 10)
    
    # Step 6: Check the modulo condition
    if int(converted_iban) % 97 == 1:
        return True
    
    return False

# Example usage:
if __name__ == "__main__":
    print(validate_iban("GB82 WEST 1234 5698 7654 32"))  # True
    print(validate_iban("GB82 WEST 1234 5698 7654 33"))  # False
    print(validate_iban("DE89 3704 0044 0532 0130 00"))  # True
