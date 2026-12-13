def mask_pan(pan: str) -> str:
    # Step 1: Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters and count digits
    digits = []
    for char in pan:
        if char.isdigit():
            digits.append(char)
        elif char not in (' ', '-'):
            raise ValueError("Invalid character in PAN")
    
    num_digits = len(digits)
    
    # Step 3: Validate number of digits
    if num_digits < 13 or num_digits > 19:
        raise ValueError("The PAN must have between 13 and 19 digits")
    
    # Step 4: Mask the PAN while preserving spaces and hyphens
    masked_pan = []
    digit_count = 0
    
    for char in pan:
        if char.isdigit():
            if digit_count < 6 or digit_count >= num_digits - 4:
                masked_pan.append(char)
            else:
                masked_pan.append('*')
            digit_count += 1
        else:
            masked_pan.append(char)  # Preserve spaces and hyphens
            
    return ''.join(masked_pan)

# Example Usage
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))  # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))  # -> "4111 11** **** 1111"
    try:
        print(mask_pan("4111a11111111111"))  # -> ValueError is raised
    except ValueError as e:
        print(e)
