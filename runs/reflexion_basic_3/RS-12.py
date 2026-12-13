from decimal import Decimal
from datetime import datetime, timezone
from typing import List, Dict

def velocity_flags(txns: List[Dict]) -> List[str]:
    v1_flag = False
    v2_flag = False
    v1_transactions = []  # for V1 calculations
    v2_transactions = []  # for V2 calculations

    # Separate transactions into two categories
    for txn in txns:
        if txn['channel'] == 'cnp':
            v1_transactions.append(txn)
        elif txn['channel'] == 'cp':
            v2_transactions.append(txn)

    # Check for V1 violations
    if len(v1_transactions) >= 3:
        # Sort by timestamp
        v1_transactions.sort(key=lambda x: x['ts'])
        for i in range(len(v1_transactions) - 2):
            for j in range(i + 2, len(v1_transactions)):
                if (v1_transactions[j]['ts'] - v1_transactions[i]['ts']).total_seconds() <= 600:
                    total_amount = sum(txn['amount'] for txn in v1_transactions[i:j+1])
                    if total_amount > Decimal("1000.00"):
                        v1_flag = True
                        break
            if v1_flag:
                break

    # Check for V2 violations
    if len(v2_transactions) >= 2:
        # Sort by timestamp
        v2_transactions.sort(key=lambda x: x['ts'])
        for i in range(len(v2_transactions) - 1):
            for j in range(i + 1, len(v2_transactions)):
                if (v2_transactions[j]['ts'] - v2_transactions[i]['ts']).total_seconds() <= 3600:
                    if v2_transactions[i]['country'].lower() != v2_transactions[j]['country'].lower():
                        v2_flag = True
                        break
            if v2_flag:
                break

    # Collecting results
    results = []
    if v1_flag:
        results.append("V1")
    if v2_flag:
        results.append("V2")

    return results
