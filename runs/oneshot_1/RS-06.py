def mask_pan(pan: str) -> str:
    # Step 1: Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters
    if any(c not in "0123456789 -|" for c in pan):
        raise ValueError("PAN contains invalid characters.")
    
    # Step 3: Count digits
    digits = [c for c in pan if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        raise ValueError("PAN must contain between 13 and 19 digits.")
    
    # Step 4: Keep first 6 and last 4 digits, mask others
    masked_pan = ""
    digit_count = 0
    for c in pan:
        if c.isdigit():
            if digit_count < 6 or digit_count >= len(digits) - 4:
                masked_pan += c
            else:
                masked_pan += '*'
            digit_count += 1
        else:
            masked_pan += c  # add non-digit characters (spaces and hyphens) as is
            
    return masked_pan

# Example usage
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))           # should display "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))       # should display "4111 11** **** 1111"
    # raise ValueError
    # print(mask_pan("4111a11111111111"))  
