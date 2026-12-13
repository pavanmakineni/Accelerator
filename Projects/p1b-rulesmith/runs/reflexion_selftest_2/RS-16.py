from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    if payment < 0:
        raise ValueError("Payment cannot be negative.")
    
    allocation = {balance['name']: Decimal('0.00') for balance in balances}
    allocation['overpayment'] = Decimal('0.00')

    # Handle the case where the payment is less than or equal to the minimum payment
    if payment < min_payment:
        # Sort balances by lowest APR to highest
        sorted_balances = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
        for balance in sorted_balances:
            if payment <= 0:
                break
            amount_to_pay = min(balance['balance'] - allocation[balance['name']], payment)
            allocation[balance['name']] += amount_to_pay
            payment -= amount_to_pay
        
        # Return unused payment as overpayment
        allocation['overpayment'] = payment if payment > 0 else Decimal('0.00')
        return allocation

    # Handle payment above the minimum
    remaining_payment = payment - min_payment

    # First allocate up to min_payment to lowest APR
    sorted_balances = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
    
    # Allocate min_payment
    for balance in sorted_balances:
        if min_payment <= 0:
            break
        amount_to_pay = min(balance['balance'] - allocation[balance['name']], min_payment)
        allocation[balance['name']] += amount_to_pay
        min_payment -= amount_to_pay
    
    # Allocate remaining payment to highest APR
    sorted_balances = sorted(balances, key=lambda x: (-x['apr'], balances.index(x)))
    
    # Allocate the remaining payment above min_payment
    for balance in sorted_balances:
        if remaining_payment <= 0:
            break
        amount_to_pay = min(balance['balance'] - allocation[balance['name']], remaining_payment)
        allocation[balance['name']] += amount_to_pay
        remaining_payment -= amount_to_pay

    # Compute the overpayment
    allocation['overpayment'] = max(Decimal('0.00'), remaining_payment)

    return allocation
