from decimal import Decimal
from datetime import datetime, timezone
from typing import List, Dict

def velocity_flags(txns: List[Dict]) -> List[str]:
    V1, V2 = [], []

    # Separate transactions by channel
    cnp_txns = [txn for txn in txns if txn['channel'] == 'cnp']
    cp_txns = [txn for txn in txns if txn['channel'] == 'cp']

    # Check for V1 conditions
    if len(cnp_txns) >= 3:
        # Sort cnp transactions by timestamp
        cnp_txns.sort(key=lambda x: x['ts'])
        amounts = []
        
        # Check for each sliding window
        for i in range(len(cnp_txns)):
            amounts.clear()  # Clear amounts list for each new starting point
            total_sum = Decimal('0.00')
            for j in range(i, len(cnp_txns)):
                time_diff = (cnp_txns[j]['ts'] - cnp_txns[i]['ts']).total_seconds() / 60.0
                if time_diff > 10:  # More than 10 minutes apart
                    break
                amounts.append(cnp_txns[j]['amount'])
                total_sum += cnp_txns[j]['amount']
                if len(amounts) >= 3 and total_sum > 1000:
                    V1.append("V1")
                    break  # No need to check more for this starting point

    # Check for V2 conditions
    if len(cp_txns) >= 2:
        # Sort cp transactions by timestamp
        cp_txns.sort(key=lambda x: x['ts'])
        
        # Check pairs of cp transactions for V2
        for i in range(len(cp_txns)):
            for j in range(i + 1, len(cp_txns)):
                time_diff = (cp_txns[j]['ts'] - cp_txns[i]['ts']).total_seconds() / 60.0
                if time_diff > 60:  # More than 60 minutes apart
                    break
                if cp_txns[i]['country'].lower() != cp_txns[j]['country'].lower():
                    V2.append("V2")
                    break  # No need to check more for this starting point

    # Sort the list of fired rule IDs before returning
    return sorted(set(V1 + V2))
