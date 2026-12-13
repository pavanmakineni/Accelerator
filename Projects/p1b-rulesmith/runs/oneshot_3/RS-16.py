from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    allocation = {balance['name']: Decimal('0.00') for balance in balances}
    allocation["overpayment"] = Decimal('0.00')
    
    # Handle payments up to min_payment
    if payment < min_payment:
        # Sort balances by APR ascending (lowest APR first)
        sorted_balances = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
        for balance in sorted_balances:
            if payment > 0:
                to_pay = min(payment, balance['balance'])
                allocation[balance['name']] += to_pay
                payment -= to_pay
            else:
                break
    else:
        # Handle payments above min_payment
        remaining_payment = payment - min_payment
        
        # Sort balances by APR ascending for the first part of the payment
        sorted_balances = sorted(balances, key=lambda x: (x['apr'], balances.index(x)))
        for balance in sorted_balances:
            if payment > 0:
                to_pay = min(min(balance['balance'], payment))
                allocation[balance['name']] += to_pay
                payment -= to_pay
            else:
                break

        # Now we handle the remaining_payment above min_payment
        sorted_balances = sorted(balances, key=lambda x: (-x['apr'], balances.index(x)))
        for balance in sorted_balances:
            if remaining_payment > 0:
                to_pay = min(remaining_payment, balance['balance'] - allocation[balance['name']])
                allocation[balance['name']] += to_pay
                remaining_payment -= to_pay
            else:
                break

    allocation['overpayment'] = max(Decimal('0.00'), payment + remaining_payment)
    return allocation

# Example runs for testing 
if __name__ == "__main__":
    print(allocate_payment(Decimal("300"), Decimal("100"), [
        {"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")},
        {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")},
        {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}
    ]))

    print(allocate_payment(Decimal("4000"), Decimal("100"), [
        {"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")},
        {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")},
        {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}
    ]))

    print(allocate_payment(Decimal("50"), Decimal("100"), [
        {"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")},
        {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")},
        {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}
    ]))
