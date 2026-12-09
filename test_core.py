import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy

def run():
    m = Mandate(mandate_id="m-001", version=3, principal_id="user-1")
    print("Mandate created:", m.mandate_id, "status:", m.status)
    print("Hash:", m.hash()[:16], "...")

    # 1. Normal payment
    intent1 = {"amount": 480, "category": "groceries", "counterparty": "market-1", "agent_id": "agent-shop"}
    r1 = check_policy(intent1, m, principal_spent=6100)
    print("\n1. Normal 480:", "PASS" if r1.passed else f"FAIL ({r1.reason})")

    # 2. Exceeds per-tx
    intent2 = {"amount": 4500, "category": "groceries", "counterparty": "market-1"}
    r2 = check_policy(intent2, m, principal_spent=6100)
    print("2. 4500 per-tx:", "PASS" if r2.passed else f"FAIL ({r2.reason})")

    # 3. Principal limit
    intent3 = {"amount": 5000, "category": "groceries", "counterparty": "market-1"}
    r3 = check_policy(intent3, m, principal_spent=6100)
    print("3. Principal limit:", "PASS" if r3.passed else f"FAIL ({r3.reason})")

    # 4. Revoke
    m.revoke()
    r4 = check_policy(intent1, m, principal_spent=6100)
    print("4. After revoke:", "PASS" if r4.passed else f"FAIL ({r4.reason})")

    # 5. Pending weakening
    m2 = Mandate(mandate_id="m-001", version=3, principal_id="user-1")
    pending = m2.propose_weakening(new_limits={"max_amount_per_tx": 20000, "max_amount_per_period": 50000})
    r5 = check_policy(intent1, pending, principal_spent=6100)
    print("5. Pending mandate:", "PASS" if r5.passed else f"FAIL ({r5.reason})")
    print("   Pending expired?", pending.is_pending_expired(hours=0))

if __name__ == "__main__":
    run()
