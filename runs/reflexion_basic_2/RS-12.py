from decimal import Decimal
from datetime import datetime, timedelta, timezone

def velocity_flags(txns: list) -> list:
    v1_fired = False
    v2_fired = False
    
    # Extract relevant transactions for V1 and V2
    cnp_txns = [txn for txn in txns if txn['channel'] == 'cnp']
    cp_txns = [txn for txn in txns if txn['channel'] == 'cp']
    
    # Check for V1
    if len(cnp_txns) >= 3:
        # Sorting the transactions by timestamp
        cnp_txns.sort(key=lambda x: x['ts'])
        for i in range(len(cnp_txns) - 2):
            txn1 = cnp_txns[i]
            txn3 = cnp_txns[i + 2]
            time_diff = txn3['ts'] - txn1['ts']
            total_amount = sum(txn['amount'] for txn in cnp_txns[i:i + 3])
            if time_diff <= timedelta(minutes=10) and total_amount > Decimal('1000.00'):
                v1_fired = True
                break

    # Check for V2
    if len(cp_txns) >= 2:
        for i in range(len(cp_txns)):
            for j in range(i + 1, len(cp_txns)):
                txn1 = cp_txns[i]
                txn2 = cp_txns[j]
                time_diff = txn2['ts'] - txn1['ts']
                if time_diff <= timedelta(minutes=60) and txn1['country'].lower() != txn2['country'].lower():
                    v2_fired = True
                    break
            if v2_fired:
                break

    # Collect firing rule IDs
    fired_rules = []
    if v1_fired:
        fired_rules.append("V1")
    if v2_fired:
        fired_rules.append("V2")

    return sorted(fired_rules)
