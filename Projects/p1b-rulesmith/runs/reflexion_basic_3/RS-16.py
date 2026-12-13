from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    # Initialize result dictionary with zero values
    result = {balance['name']: Decimal("0.00") for balance in balances}
    result["overpayment"] = Decimal("0.00")
    
    # Create a copy of balances for modification
    remaining_balances = [{**balance} for balance in balances]

    if payment < min_payment:
        # Handle payment less than min_payment
        # Sort balances by APR (lowest first) and then by their original order
        sorted_balances = sorted(remaining_balances, key=lambda x: (x['apr'], remaining_balances.index(x)))
        
        for balance in sorted_balances:
            if payment <= 0:
                break
            amount_to_pay = min(payment, balance['balance'])
            result[balance['name']] += amount_to_pay
            payment -= amount_to_pay
            balance['balance'] -= amount_to_pay  # Update remaining balance

    else:
        # Split the payment into two parts: up to min_payment and above
        # Part 1: Allocate up to min_payment to the lowest APR
        sorted_balances = sorted(remaining_balances, key=lambda x: (x['apr'], remaining_balances.index(x)))
        
        for balance in sorted_balances:
            if payment <= 0 or min_payment <= 0:
                break
            amount_to_pay = min(min_payment, balance['balance'], payment)
            result[balance['name']] += amount_to_pay
            payment -= amount_to_pay
            min_payment -= amount_to_pay
            balance['balance'] -= amount_to_pay  # Update remaining balance

        # Part 2: Allocate anything above min_payment to the highest APR
        if payment > 0:
            sorted_balances = sorted(remaining_balances, key=lambda x: (-x['apr'], remaining_balances.index(x)))
            
            for balance in sorted_balances:
                if payment <= 0:
                    break
                amount_to_pay = min(balance['balance'], payment)
                result[balance['name']] += amount_to_pay
                payment -= amount_to_pay
                balance['balance'] -= amount_to_pay  # Update remaining balance

    # Any leftover payment is considered overpayment
    if payment > 0:
        result["overpayment"] = Decimal(payment)

    # Ensure all values are represented as Decimal with two decimal places
    for key in result:
        result[key] = result[key].quantize(Decimal("0.00"))

    return result
