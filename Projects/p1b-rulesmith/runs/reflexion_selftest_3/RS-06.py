def mask_pan(pan: str) -> str:
    # Strip leading and trailing whitespace
    pan = pan.strip()

    # Validate characters and count digits
    digit_count = 0
    for char in pan:
        if char.isdigit():
            digit_count += 1
        elif char not in ' -':
            raise ValueError("Invalid character in card number.")

    # Check the number of digits
    if not (13 <= digit_count <= 19):
        raise ValueError("Number of digits must be between 13 and 19.")

    # Masking logic
    masked_pan = []
    digit_index = 0

    for char in pan:
        if char.isdigit():
            if digit_index < 6 or digit_index >= digit_count - 4:
                masked_pan.append(char)
            else:
                masked_pan.append('*')
            digit_index += 1
        else:
            masked_pan.append(char)

    return ''.join(masked_pan)

# Example usage (for verification)
if __name__ == "__main__":
    print(mask_pan("4111111111111111"))  # -> "411111******1111"
    print(mask_pan("4111 1111 1111 1111"))  # -> "4111 11** **** 1111"
    # The following line is expected to raise a ValueError.
    # print(mask_pan("4111a11111111111"))
