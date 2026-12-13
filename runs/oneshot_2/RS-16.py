from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    # Initialize the result dictionary with zeroed amounts
    result = {balance['name']: Decimal('0.00') for balance in balances}
    result['overpayment'] = Decimal('0.00')

    # Separate balances for allocation based on payment amount
    if payment < min_payment:
        # Case when total payment is less than min_payment
        balances_sorted = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
        
        for balance in balances_sorted:
            if payment <= 0:
                break
            amount_to_pay = min(balance['balance'], payment)
            result[balance['name']] += amount_to_pay
            payment -= amount_to_pay
        
        # The remaining payment is considered overpayment
        if payment > 0:
            result['overpayment'] += payment

    else:
        # Case when payment is greater than or equal to min_payment
        balances_low = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
        balances_high = sorted(balances, key=lambda x: (-x['apr'], balances.index(x)))

        # Allocate up to min_payment to the lowest APR balances
        for balance in balances_low:
            if payment <= 0:
                break
            amount_to_pay = min(balance['balance'], payment)
            result[balance['name']] += amount_to_pay
            payment -= amount_to_pay
        
        # After allocating min_payment, any additional payment goes to the highest APR balances
        for balance in balances_high:
            if payment <= 0:
                break
            amount_to_pay = min(balance['balance'], payment)
            result[balance['name']] += amount_to_pay
            payment -= amount_to_pay
        
        # The remaining payment is considered overpayment
        if payment > 0:
            result['overpayment'] += payment
    
    return {name: round(amount, 2) for name, amount in result.items()}
