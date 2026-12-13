from decimal import Decimal
from datetime import datetime, timezone
from itertools import combinations

def velocity_flags(txns: list) -> list:
    v1_threshold = Decimal("1000.00")
    v1_transactions = []
    v2_transactions = []

    # Separate transactions by type
    for txn in txns:
        if txn['channel'] == 'cnp':
            v1_transactions.append(txn)
        elif txn['channel'] == 'cp':
            v2_transactions.append(txn)

    # Check for V1
    v1_fired = False
    if len(v1_transactions) >= 3:
        for i in range(len(v1_transactions)):
            current_window = []
            total_amount = Decimal('0.00')
            for j in range(i, len(v1_transactions)):
                if (v1_transactions[j]['ts'] - v1_transactions[i]['ts']).total_seconds() <= 600:  # 10 minutes in seconds
                    current_window.append(v1_transactions[j])
                    total_amount += v1_transactions[j]['amount']
                else:
                    break

            if len(current_window) >= 3 and total_amount > v1_threshold:
                v1_fired = True
                break

    # Check for V2
    v2_fired = False
    if len(v2_transactions) >= 2:
        for (txn1, txn2) in combinations(v2_transactions, 2):
            if (txn1['ts'] - txn2['ts']).total_seconds() <= 3600:  # 60 minutes in seconds
                if txn1['country'].lower() != txn2['country'].lower():  # Ensure different countries (case insensitive)
                    v2_fired = True
                    break
        if v2_fired:
            # No need to check further once V2 condition is satisfied
            pass

    # Prepare result
    result = []
    if v1_fired:
        result.append("V1")
    if v2_fired:
        result.append("V2")

    return sorted(result)
