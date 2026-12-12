from decimal import Decimal
from datetime import datetime, timezone
from collections import defaultdict

def velocity_flags(txns: list) -> list:
    v1_fired = False
    v2_fired = False

    # Gather CNP transactions for V1
    cnp_transactions = []
    
    # Gather CP transactions for V2
    cp_transactions = []

    for txn in txns:
        if txn['channel'] == 'cnp':
            cnp_transactions.append(txn)
        elif txn['channel'] == 'cp':
            cp_transactions.append(txn)

    # Check for V1: 3 or more cnp transactions in a 10-minute window with a total amount > $1,000
    cnp_transactions.sort(key=lambda x: x['ts'])

    for i in range(len(cnp_transactions)):
        total_amount = Decimal('0.00')
        count = 0

        for j in range(i, len(cnp_transactions)):
            if (cnp_transactions[j]['ts'] - cnp_transactions[i]['ts']).total_seconds() <= 600:
                total_amount += cnp_transactions[j]['amount']
                count += 1
                if count >= 3 and total_amount > Decimal('1000.00'):
                    v1_fired = True
                    break
            else:
                break
        if v1_fired:
            break

    # Check for V2: 2 cp transactions in different countries at most 60 minutes apart
    cp_seen_countries = defaultdict(list)

    for txn in cp_transactions:
        cp_seen_countries[txn['country'].lower()].append(txn)

    cp_countries = list(cp_seen_countries.keys())
    for i in range(len(cp_countries)):
        for j in range(i + 1, len(cp_countries)):
            country_a = cp_countries[i]
            country_b = cp_countries[j]
            txns_a = cp_seen_countries[country_a]
            txns_b = cp_seen_countries[country_b]

            for txn_a in txns_a:
                for txn_b in txns_b:
                    if abs((txn_a['ts'] - txn_b['ts']).total_seconds()) <= 3600:
                        v2_fired = True
                        break
                if v2_fired:
                    break
            if v2_fired:
                break
        if v2_fired:
            break

    result = []
    if v1_fired:
        result.append("V1")
    if v2_fired:
        result.append("V2")
    
    return sorted(result)
