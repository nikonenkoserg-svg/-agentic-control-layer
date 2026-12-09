import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope, Signal
from gate import decide

def run():
    m = Mandate(mandate_id="m-001", version=3, principal_id="user-1")
    print("=== Full chain test ===\n")

    # Case 1: Clean
    intent = {"amount": 480, "category": "groceries", "counterparty": "market-1", "agent_id": "agent-shop"}
    pr = check_policy(intent, m, 6100)
    env = Envelope(intent=intent, mandate_id=m.mandate_id, mandate_version=m.version, mandate_hash=m.hash())
    decision = decide(pr, env.signals)
    print(f"1. Clean: {decision.outcome} ({decision.rule})")
    print(f"   Envelope hash: {env.hash()[:16]}...")

    # Case 2: High signal (dynamics)
    signals_high = [Signal("dynamics", "high", "freq x5 at 22% remaining")]
    decision2 = decide(pr, signals_high)
    print(f"2. High signal: {decision2.outcome} ({decision2.rule})")

    # Case 3: Medium signal (new counterparty)
    signals_med = [Signal("new_counterparty", "medium", "not in allow-list")]
    decision3 = decide(pr, signals_med)
    print(f"3. Medium signal: {decision3.outcome} ({decision3.rule})")

    # Case 4: Policy fail
    bad_intent = {"amount": 5000, "category": "groceries", "counterparty": "market-1"}
    pr_bad = check_policy(bad_intent, m, 6100)
    decision4 = decide(pr_bad, [])
    print(f"4. Policy fail: {decision4.outcome} ({decision4.rule}) — {decision4.details}")

    # Case 5: Irreversible high materiality
    decision5 = decide(pr, [], {"reversible": False, "materiality": "high"})
    print(f"5. Irreversible high: {decision5.outcome} ({decision5.rule})")

if __name__ == "__main__":
    run()
