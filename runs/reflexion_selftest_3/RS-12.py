from decimal import Decimal
from datetime import datetime, timezone

def velocity_flags(txns: list) -> list:
    v1_transactions = []
    v2_transactions = []

    # Separate transactions into v1 and v2 categories
    for txn in txns:
        if txn['channel'] == 'cnp':
            v1_transactions.append(txn)
        elif txn['channel'] == 'cp':
            v2_transactions.append(txn)

    v1_flag = False
    v2_flag = False

    # Check for V1 violations
    n = len(v1_transactions)
    if n >= 2:  # At least two transactions are needed to fire V1
        v1_transactions.sort(key=lambda x: x['ts'])
        
        # Sliding window approach for V1
        for i in range(n):
            amount_sum = v1_transactions[i]['amount']
            for j in range(i + 1, n):
                # Check if the transactions are within 10 minutes
                if (v1_transactions[j]['ts'] - v1_transactions[i]['ts']).total_seconds() > 600:  
                    break
                amount_sum += v1_transactions[j]['amount']
                if amount_sum > Decimal("1000.00"):
                    v1_flag = True
                    break
            if v1_flag:
                break

    # Check for V2 violations
    if len(v2_transactions) >= 2:
        seen_countries = {}
        for txn in v2_transactions:
            country = txn['country'].lower()
            if country not in seen_countries:
                seen_countries[country] = []
            seen_countries[country].append(txn)

        countries = list(seen_countries.keys())
        m = len(countries)

        for i in range(m):
            for j in range(i + 1, m):
                for txn1 in seen_countries[countries[i]]:
                    for txn2 in seen_countries[countries[j]]:
                        if (txn2['ts'] - txn1['ts']).total_seconds() <= 3600:  # 60 minutes
                            v2_flag = True
                            break
                    if v2_flag:
                        break
                if v2_flag:
                    break
            if v2_flag:
                break

    result = []
    if v1_flag:
        result.append("V1")
    if v2_flag:
        result.append("V2")
    
    return result
