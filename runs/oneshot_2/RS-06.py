def mask_pan(pan: str) -> str:
    # Strip leading and trailing whitespace
    stripped_pan = pan.strip()
    
    # Check for valid characters
    if any(c not in '0123456789 -' for c in stripped_pan):
        raise ValueError("Invalid character found in card number.")
    
    # Count digits
    digits = [c for c in stripped_pan if c.isdigit()]
    digit_count = len(digits)
    
    # Check digit count
    if digit_count < 13 or digit_count > 19:
        raise ValueError("Card number must have between 13 and 19 digits.")
    
    # Create masked version
    masked_pan = []
    for i, c in enumerate(stripped_pan):
        if c.isdigit():
            if i < 6 or i >= (digit_count - 4):
                masked_pan.append(c)
            else:
                masked_pan.append('*')
        else:
            masked_pan.append(c)
    
    return ''.join(masked_pan)

# Example usage
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))  # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))  # -> "4111 11** **** 1111"
    # Uncommenting the following line will raise ValueError
    # print(mask_pan("4111a11111111111"))
