def mask_pan(pan: str) -> str:
    # Step 1: Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters: digits, spaces, and hyphens only
    if any(c not in '0123456789 -' for c in pan):
        raise ValueError("Invalid characters in PAN.")
    
    # Step 3: Count digits
    digits = [c for c in pan if c.isdigit()]
    digit_count = len(digits)
    
    if digit_count < 13 or digit_count > 19:
        raise ValueError("Number of digits should be between 13 and 19.")
    
    # Step 4: Mask the digits
    masked_pan = ''
    digit_index = 0
    
    for c in pan:
        if c.isdigit():
            if digit_index < 6 or digit_index >= digit_count - 4:
                masked_pan += c  # Keep the first 6 and last 4 digits
            else:
                masked_pan += '*'  # Mask the other digits
            digit_index += 1
        else:
            masked_pan += c  # Keep spaces and hyphens as they are
            
    return masked_pan

# Test cases
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))          # Expected: "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))       # Expected: "4111 11** **** 1111"
    try:
        print(mask_pan("4111a11111111111"))       # Should raise ValueError
    except ValueError as e:
        print(e)
