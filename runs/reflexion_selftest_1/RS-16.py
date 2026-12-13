from decimal import Decimal
from typing import List, Dict

def allocate_payment(payment: Decimal, min_payment: Decimal, balances: List[Dict[str, Decimal]]) -> Dict[str, Decimal]:
    # Initialize allocation dictionary
    allocation = {balance["name"]: Decimal("0.00") for balance in balances}
    overpayment = Decimal("0.00")

    # Sort balances for allocation
    balances_sorted_low = sorted(balances, key=lambda x: (x["apr"], balances.index(x)))
    balances_sorted_high = sorted(balances, key=lambda x: (-x["apr"], balances.index(x)))

    if payment < min_payment:
        # Distribute the payment to the lowest APR balances only
        for balance in balances_sorted_low:
            if payment <= 0:
                break
            amount_to_pay = min(balance["balance"], payment)
            allocation[balance["name"]] += amount_to_pay
            payment -= amount_to_pay
    else:
        # Allocate payments up to min_payment to the lowest APR balances
        min_payment_allocated = Decimal("0.00")
        for balance in balances_sorted_low:
            if min_payment_allocated >= min_payment or payment <= 0:
                break
            amount_to_pay = min(balance["balance"], payment)
            allocation[balance["name"]] += amount_to_pay
            payment -= amount_to_pay
            min_payment_allocated += amount_to_pay

        # After minimum payment, allocate the remaining payment to highest APR balances
        for balance in balances_sorted_high:
            if payment <= 0:
                break
            amount_to_pay = min(balance["balance"], payment)
            allocation[balance["name"]] += amount_to_pay
            payment -= amount_to_pay

    # Calculate overpayment
    overpayment = max(Decimal("0.00"), payment)
    allocation["overpayment"] = overpayment.quantize(Decimal("0.01"))

    return {name: allocation[name].quantize(Decimal("0.01")) for name in allocation}

# Example tests
if __name__ == "__main__":
    print(allocate_payment(Decimal("300"), Decimal("100"), 
                           [{"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")}, 
                            {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")}, 
                            {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}]))
    
    print(allocate_payment(Decimal("4000"), Decimal("100"), 
                           [{"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")}, 
                            {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")}, 
                            {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}]))
    
    print(allocate_payment(Decimal("50"), Decimal("100"), 
                           [{"name": "purchase", "apr": Decimal("20"), "balance": Decimal("1000")}, 
                            {"name": "cash", "apr": Decimal("25"), "balance": Decimal("500")}, 
                            {"name": "promo", "apr": Decimal("0"), "balance": Decimal("2000")}]))

