def mask_pan(pan: str) -> str:
    # Step 1: Strip whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters
    if any(c not in '0123456789 -' for c in pan):
        raise ValueError("Invalid character found in PAN.")
    
    # Step 3: Count digits
    digits = [c for c in pan if c.isdigit()]
    digit_count = len(digits)
    
    if digit_count < 13 or digit_count > 19:
        raise ValueError("PAN must contain between 13 and 19 digits.")
    
    # Step 4: Mask the PAN
    masked_pan = []
    digit_index = 0
    
    for c in pan:
        if c.isdigit():
            if digit_index < 6 or digit_index >= digit_count - 4:
                masked_pan.append(c)
            else:
                masked_pan.append('*')
            digit_index += 1
        else:
            masked_pan.append(c)  # Keep spaces and hyphens as they are
    
    return ''.join(masked_pan)

# Test cases
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))  # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))  # -> "4111 11** **** 1111"
    try:
        print(mask_pan("4111a11111111111"))  # -> ValueError
    except ValueError as e:
        print(e)
