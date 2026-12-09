import sys
sys.path.append("/workspace/artifacts/control_layer")

from signals import generate_signals
from gate import decide
from policy import check_policy, PolicyResult

def run():
    print("=== Configurable thresholds ===\n")
    intent = {"amount": 400, "category": "groceries", "counterparty": "market-1"}
    pr = PolicyResult(True)

    # Default thresholds (4 / 0.30)
    sigs = generate_signals(intent, recent_tx_count=5, remaining_limit_ratio=0.25)
    d = decide(pr, sigs)
    print(f"Default (x5 at 25%): {d.outcome}")

    # Stricter threshold
    sigs = generate_signals(intent, recent_tx_count=5, remaining_limit_ratio=0.25,
                            dynamics_freq_threshold=6)
    d = decide(pr, sigs)
    print(f"Stricter freq>=6:     {d.outcome}")

    # Looser remaining
    sigs = generate_signals(intent, recent_tx_count=3, remaining_limit_ratio=0.40,
                            dynamics_remaining_threshold=0.50)
    d = decide(pr, sigs)
    print(f"Looser remaining<50%: {d.outcome} (freq only 3)")

if __name__ == "__main__":
    run()
