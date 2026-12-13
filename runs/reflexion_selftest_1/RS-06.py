def mask_pan(pan: str) -> str:
    # Step 1: Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters
    if not all(c.isdigit() or c.isspace() or c == '-' for c in pan):
        raise ValueError("PAN contains invalid characters.")
    
    # Step 3: Count the digits
    digits_only = ''.join(c for c in pan if c.isdigit())
    digit_count = len(digits_only)
    
    if digit_count < 13 or digit_count > 19:
        raise ValueError("PAN must contain between 13 and 19 digits.")
    
    # Step 4: Mask the PAN
    masked_pan = ''
    digit_index = 0
    
    for c in pan:
        if c.isdigit():
            if digit_index < 6 or digit_index >= digit_count - 4:
                masked_pan += c
            else:
                masked_pan += '*'
            digit_index += 1
        else:
            masked_pan += c  # Preserve spaces and hyphens
    
    return masked_pan

# Examples for testing
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))          # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))      # -> "4111 11** **** 1111"
    try:
        print(mask_pan("4111a11111111111"))      # -> ValueError is raised
    except ValueError as e:
        print(e)
