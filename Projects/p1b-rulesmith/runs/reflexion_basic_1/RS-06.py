def mask_pan(pan: str) -> str:
    # Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Validate the input and gather digits
    digits = []
    masked_pan = list(pan)  # Initialize masked_pan as a list to modify later

    for char in pan:
        if char.isdigit():
            digits.append(char)
        elif char not in (' ', '-'):
            raise ValueError("Invalid character found in PAN")
    
    # Check the digit count
    if not (13 <= len(digits) <= 19):
        raise ValueError("PAN must contain between 13 and 19 digits")

    # Keep the first 6 and last 4 digits
    first_six = digits[:6]
    last_four = digits[-4:]
    
    masked_digits = ['*'] * (len(digits) - 10)  # Mask the digits in between
    final_digits = first_six + masked_digits + last_four

    # Replace the digits in masked_pan based on the original input
    digit_index = 0
    for i in range(len(masked_pan)):
        if masked_pan[i].isdigit():
            masked_pan[i] = final_digits[digit_index]
            digit_index += 1
    
    return ''.join(masked_pan)

# Example usage
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))       # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))    # -> "4111 11** **** 1111"
    # Uncomment the following line to see the ValueError
    # print(mask_pan("4111a11111111111"))     # -> ValueError is raised
