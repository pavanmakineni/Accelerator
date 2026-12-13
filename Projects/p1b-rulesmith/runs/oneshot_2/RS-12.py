from decimal import Decimal
from datetime import datetime, timedelta, timezone

def velocity_flags(txns: list) -> list:
    v1_triggered = False
    v2_triggered = False
    
    # V1 Check
    cnp_txns = [txn for txn in txns if txn['channel'] == 'cnp']
    cnp_txns.sort(key=lambda x: x['ts'])
    
    for i in range(len(cnp_txns)):
        amount_sum = cnp_txns[i]['amount']
        for j in range(i + 1, len(cnp_txns)):
            if (cnp_txns[j]['ts'] - cnp_txns[i]['ts']) <= timedelta(minutes=10):
                amount_sum += cnp_txns[j]['amount']
            else:
                break
                
            if amount_sum > Decimal('1000.00'):
                v1_triggered = True
                break
        if v1_triggered:
            break
    
    # V2 Check
    cp_txns = [txn for txn in txns if txn['channel'] == 'cp']
    
    for i in range(len(cp_txns)):
        for j in range(i + 1, len(cp_txns)):
            if (cp_txns[j]['ts'] - cp_txns[i]['ts']) <= timedelta(minutes=60):
                if cp_txns[i]['country'].lower() != cp_txns[j]['country'].lower():
                    v2_triggered = True
                    break
        if v2_triggered:
            break
    
    result = []
    if v1_triggered:
        result.append("V1")
    if v2_triggered:
        result.append("V2")
    
    return result
