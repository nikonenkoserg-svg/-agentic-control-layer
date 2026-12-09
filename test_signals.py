import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope
from gate import decide
from signals import generate_signals

def run():
    m = Mandate("m-001", 3, "user-1")
    print("=== Signals + Gate ===\n")

    intent = {"amount": 400, "category": "groceries", "counterparty": "market-1"}

    # 1. Normal
    sigs = generate_signals(intent, recent_tx_count=1, remaining_limit_ratio=0.7, counterparty_in_allow=True)
    pr = check_policy(intent, m, 3000)
    d = decide(pr, sigs)
    print(f"1. Normal: signals={len(sigs)} → {d.outcome}")

    # 2. High dynamics
    sigs = generate_signals(intent, recent_tx_count=5, remaining_limit_ratio=0.22, counterparty_in_allow=True)
    d = decide(pr, sigs)
    print(f"2. High dynamics: {d.outcome} ({d.rule}) — {d.details}")

    # 3. New counterparty
    intent2 = {"amount": 250, "category": "groceries", "counterparty": "new-shop"}
    sigs = generate_signals(intent2, recent_tx_count=0, remaining_limit_ratio=0.8, counterparty_in_allow=False)
    pr2 = check_policy(intent2, m, 3000)
    d = decide(pr2, sigs)
    print(f"3. New counterparty: {d.outcome} ({d.rule})")

    # 4. Both
    sigs = generate_signals(intent2, recent_tx_count=6, remaining_limit_ratio=0.15, counterparty_in_allow=False)
    d = decide(pr2, sigs)
    print(f"4. Dynamics + new CP: {d.outcome} ({d.rule})")

if __name__ == "__main__":
    run()
