from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    # Initialize the allocation result
    result = {balance["name"]: Decimal("0.00") for balance in balances}
    result["overpayment"] = Decimal("0.00")

    # Sort balances for minimum payment allocation (by apr asc, then original order)
    min_sorted_balances = sorted(balances, key=lambda x: (x["apr"], balances.index(x)))
    
    # Total payment allocation begins
    remaining_payment = payment

    if remaining_payment < min_payment:
        # If the payment is less than min_payment, allocate it to the lowest APR balances
        for balance in min_sorted_balances:
            if remaining_payment <= 0:
                break
            amount_to_allocate = min(balance['balance'], remaining_payment)
            result[balance['name']] += amount_to_allocate
            balance['balance'] -= amount_to_allocate
            remaining_payment -= amount_to_allocate
    else:
        # Allocate the minimum part first
        min_allocation_total = Decimal("0.00")
        
        for balance in min_sorted_balances:
            if remaining_payment <= 0 or min_allocation_total >= min_payment:
                break
            amount_to_allocate = min(balance['balance'], remaining_payment, min_payment - min_allocation_total)
            result[balance['name']] += amount_to_allocate
            balance['balance'] -= amount_to_allocate
            remaining_payment -= amount_to_allocate
            min_allocation_total += amount_to_allocate
        
        # Allocate the remaining payment above min_payment
        max_sorted_balances = sorted(balances, key=lambda x: (-x["apr"], balances.index(x)))
        
        for balance in max_sorted_balances:
            if remaining_payment <= 0:
                break
            amount_to_allocate = min(balance['balance'], remaining_payment)
            result[balance['name']] += amount_to_allocate
            balance['balance'] -= amount_to_allocate
            remaining_payment -= amount_to_allocate
    
    # Any remaining payment is considered overpayment
    if remaining_payment > 0:
        result["overpayment"] = remaining_payment.quantize(Decimal("0.00"))
    
    return result
