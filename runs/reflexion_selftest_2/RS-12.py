from decimal import Decimal
from datetime import datetime, timedelta, timezone

def velocity_flags(txns: list) -> list:
    v1_fired = False
    v2_fired = False

    # Process transactions for V1
    cnp_txns = sorted(
        [txn for txn in txns if txn["channel"] == "cnp"],
        key=lambda txn: txn["ts"]
    )
    
    # Check V1 conditions
    for i in range(len(cnp_txns)):
        total_amount = Decimal('0.00')
        j = i
        while j < len(cnp_txns) and (cnp_txns[j]["ts"] - cnp_txns[i]["ts"]) <= timedelta(minutes=10):
            total_amount += cnp_txns[j]["amount"]
            j += 1
        if total_amount > Decimal('1000.00'):
            v1_fired = True
            break
    
    # Process transactions for V2
    cp_txns = [
        (txn["ts"], txn["country"].lower()) for txn in txns if txn["channel"] == "cp"
    ]
    
    # Check V2 conditions
    cp_txns.sort(key=lambda x: x[0])  # Sort by timestamp
    for i in range(len(cp_txns)):
        country_set = {cp_txns[i][1]}
        j = i + 1
        while j < len(cp_txns) and (cp_txns[j][0] - cp_txns[i][0]) <= timedelta(minutes=60):
            country_set.add(cp_txns[j][1])
            j += 1
        if len(country_set) > 1:
            v2_fired = True
            break
            
    rules_triggered = []
    if v1_fired:
        rules_triggered.append("V1")
    if v2_fired:
        rules_triggered.append("V2")

    return sorted(rules_triggered)
