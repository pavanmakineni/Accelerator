from decimal import Decimal
from datetime import datetime, timedelta, timezone


def velocity_flags(txns: list) -> list:
    v1_flag = False
    v2_flag = False
    
    # Separate transactions into categories
    cnp_txns = [txn for txn in txns if txn["channel"] == "cnp"]
    cp_txns = [txn for txn in txns if txn["channel"] == "cp"]

    # Check for V1 conditions
    if len(cnp_txns) >= 3:
        # Sort transactions by timestamp
        cnp_txns.sort(key=lambda x: x["ts"])
        for i in range(len(cnp_txns) - 2):
            # Check the time window of 10 minutes
            start_time = cnp_txns[i]["ts"]
            end_time = cnp_txns[i + 2]["ts"]
            if (end_time - start_time) <= timedelta(minutes=10):
                total_amount = sum(txn["amount"] for txn in cnp_txns[i:i + 3])
                if total_amount > Decimal("1000.00"):
                    v1_flag = True
                    break

    # Check for V2 conditions
    if len(cp_txns) >= 2:
        # Sort transactions by timestamp
        cp_txns.sort(key=lambda x: x["ts"])
        for i in range(len(cp_txns) - 1):
            # Check the time window of 60 minutes
            start_time = cp_txns[i]["ts"]
            end_time = cp_txns[i + 1]["ts"]
            if (end_time - start_time) <= timedelta(minutes=60):
                if cp_txns[i]["country"].lower() != cp_txns[i + 1]["country"].lower():
                    v2_flag = True
                    break

    # Prepare result based on flags
    result = []
    if v1_flag:
        result.append("V1")
    if v2_flag:
        result.append("V2")
    
    return result
