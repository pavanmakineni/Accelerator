from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict]) -> Dict[str, Decimal]:
    # Initialize allocation results and overpayment
    allocation = {balance['name']: Decimal("0.00") for balance in balances}
    allocation["overpayment"] = Decimal("0.00")
    
    # Separate balances for minimum payment allocation
    balances_sorted_for_min = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
    
    # Handle minimum payment allocation
    if payment < min_payment:
        remaining_payment = payment
    else:
        remaining_payment = min_payment
    
    for balance in balances_sorted_for_min:
        if remaining_payment <= 0:
            break
        available_balance = balance['balance'] - allocation[balance['name']]
        amount_to_allocate = min(available_balance, remaining_payment)
        allocation[balance['name']] += amount_to_allocate
        remaining_payment -= amount_to_allocate

    # Handle excess payment allocation
    if payment > min_payment:
        remaining_payment = payment - min_payment
        balances_sorted_for_max = sorted(balances, key=lambda x: (-x['apr'], balances.index(x)))

        for balance in balances_sorted_for_max:
            if remaining_payment <= 0:
                break
            available_balance = balance['balance'] - allocation[balance['name']]
            amount_to_allocate = min(available_balance, remaining_payment)
            allocation[balance['name']] += amount_to_allocate
            remaining_payment -= amount_to_allocate

    # Calculate overpayment
    if remaining_payment > 0:
        allocation['overpayment'] = Decimal(remaining_payment)

    return allocation
