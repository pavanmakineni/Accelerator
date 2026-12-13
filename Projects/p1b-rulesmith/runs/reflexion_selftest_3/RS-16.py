from decimal import Decimal

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: list) -> dict:
    allocation = {balance['name']: Decimal('0.00') for balance in balances}
    allocation['overpayment'] = Decimal('0.00')

    remaining_payment = payment

    # Part 1: Allocate up to min_payment to lowest APR balances
    if remaining_payment < min_payment:
        # Allocate using the lowest APR balances only
        sorted_balances = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))

        for balance in sorted_balances:
            if remaining_payment <= 0:
                break
            amount_to_allocate = min(balance['balance'], remaining_payment)
            allocation[balance['name']] += amount_to_allocate
            remaining_payment -= amount_to_allocate
    else:
        # Allocate the min_payment using the lowest APR balances
        sorted_balances_low = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))

        for balance in sorted_balances_low:
            if remaining_payment <= 0:
                break
            amount_to_allocate = min(balance['balance'], min(remaining_payment, min_payment))
            allocation[balance['name']] += amount_to_allocate
            remaining_payment -= amount_to_allocate

        # Part 2: Allocate anything above min_payment to highest APR balances
        if remaining_payment > 0:
            sorted_balances_high = sorted(balances, key=lambda x: (-x['apr'], balances.index(x)))

            for balance in sorted_balances_high:
                if remaining_payment <= 0:
                    break
                amount_to_allocate = min(balance['balance'], remaining_payment)
                allocation[balance['name']] += amount_to_allocate
                remaining_payment -= amount_to_allocate

    # If there's any remaining payment, it's considered overpayment
    allocation['overpayment'] = max(remaining_payment, Decimal('0.00'))

    # Round to two decimal places
    return {name: round(amount, 2) for name, amount in allocation.items()}
