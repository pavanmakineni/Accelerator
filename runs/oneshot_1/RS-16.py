from decimal import Decimal
from datetime import date, datetime, timezone

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: list) -> dict:
    allocation = {balance["name"]: Decimal('0.00') for balance in balances}
    overpayment = Decimal('0.00')

    # Sort balances for min_payment allocation: lowest APR first
    min_payment_balances = sorted(balances, key=lambda x: (x["apr"], balances.index(x)))
    
    if payment < min_payment:
        # All goes to the lowest APR balances
        for balance in min_payment_balances:
            if payment <= 0:
                break
            amount_to_allocate = min(payment, balance["balance"])
            allocation[balance["name"]] += amount_to_allocate
            payment -= amount_to_allocate
    else:
        # Allocate up to min_payment
        for balance in min_payment_balances:
            if payment <= 0:
                break
            amount_to_allocate = min(payment, balance["balance"])
            allocation[balance["name"]] += amount_to_allocate
            payment -= amount_to_allocate

        # Remaining payment goes to highest APR balances
        max_payment_balances = sorted(balances, key=lambda x: (-x["apr"], balances.index(x)))
        for balance in max_payment_balances:
            if payment <= 0:
                break
            amount_to_allocate = min(payment, balance["balance"])
            allocation[balance["name"]] += amount_to_allocate
            payment -= amount_to_allocate

    if payment > 0:
        overpayment = payment
    
    allocation["overpayment"] = overpayment
    return allocation
