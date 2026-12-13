from decimal import Decimal
from datetime import date, datetime, timezone

def mask_pan(pan: str) -> str:
    # Step 1: Strip leading and trailing whitespace
    pan = pan.strip()
    
    # Step 2: Validate characters and count digits
    digit_count = 0
    masked_pan = []

    for char in pan:
        if char.isdigit():
            digit_count += 1
            masked_pan.append(char)  # Initially add the digit for masking later
        elif char in (' ', '-'):
            masked_pan.append(char)  # Keep spaces and hyphens
        else:
            raise ValueError("Invalid character in PAN.")
    
    # Step 3: Check the number of digits
    if digit_count < 13 or digit_count > 19:
        raise ValueError("PAN must contain between 13 and 19 digits.")
    
    # Step 4: Mask the PAN
    digit_index = 0
    total_digits = len(masked_pan)
    
    for i in range(total_digits):
        if masked_pan[i].isdigit():
            if digit_index > 5 and digit_index < (digit_count - 4):
                masked_pan[i] = '*'  # Replace with '*'
            digit_index += 1

    return ''.join(masked_pan)
