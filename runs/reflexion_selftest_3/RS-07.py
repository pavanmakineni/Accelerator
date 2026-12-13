def validate_iban(iban: str) -> bool:
    # Rule 1: Check if the type is string, remove spaces, and convert to upper case
    if not isinstance(iban, str):
        return False
    iban = iban.replace(" ", "").upper()

    # Rule 2: Check if it contains only A-Z and 0-9
    if not all(c.isalnum() for c in iban):
        return False

    # Rule 3: Check country code and length
    country_len = {
        'GB': 22, 'DE': 22, 'FR': 27, 'ES': 24,
        'IT': 27, 'NL': 18, 'IE': 22, 'CH': 21,
        'AE': 23, 'SA': 24
    }
    
    country_code = iban[:2]
    if country_code not in country_len or len(iban) != country_len[country_code]:
        return False

    # Rule 4: Check characters 3 and 4 must be digits
    if not iban[2:4].isdigit():
        return False

    # Rule 5: Rearrange characters and convert letters
    rearranged = iban[4:] + iban[:4]  # Move the first 4 characters to the end
    numeric_repr = ""
    
    for char in rearranged:
        if char.isdigit():
            numeric_repr += char
        else:
            numeric_repr += str(ord(char) - ord('A') + 10)  # A -> 10, B -> 11, ..., Z -> 35

    # Check if the resulting number modulo 97 equals 1
    return int(numeric_repr) % 97 == 1

# Example usage
if __name__ == "__main__":
    print(validate_iban("GB82 WEST 1234 5698 7654 32"))  # True
    print(validate_iban("GB82 WEST 1234 5698 7654 33"))  # False
    print(validate_iban("DE89 3704 0044 0532 0130 00"))  # True
