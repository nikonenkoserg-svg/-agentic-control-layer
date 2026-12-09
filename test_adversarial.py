import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope, Signal
from gate import decide
from channel_sim import execute
from log import AppendOnlyLog, LogEntry

def test_revocation_window():
    m = Mandate("m-001", 3, "user-1")
    intent = {"amount": 400, "category": "groceries", "counterparty": "market-1"}
    pr = check_policy(intent, m, 5000)
    decision = decide(pr, [])
    # Gate said Auto-Execute, but revocation arrives before channel
    result = execute("dummy", "revoked")
    assert decision.outcome == "Auto-Execute"
    assert result.status == "rejected" and result.reason == "mandate_revoked"
    return "revocation window closed"

def test_pending_mandate_blocked():
    m = Mandate("m-001", 3, "user-1")
    pending = m.propose_weakening({"max_amount_per_tx": 50000, "max_amount_per_period": 100000})
    intent = {"amount": 10000, "category": "groceries", "counterparty": "market-1"}
    pr = check_policy(intent, pending, 0)
    decision = decide(pr, [])
    assert not pr.passed and pr.reason == "mandate_pending_confirmation"
    assert decision.outcome == "Deny"
    return "pending mandate blocked"

def test_aggregate_limit():
    m = Mandate("m-001", 3, "user-1")
    # First payment within per-tx
    pr1 = check_policy({"amount": 2500, "category": "groceries", "counterparty": "market-1"}, m, 6000)
    # Second pushes over principal limit (6000+2500=8500, +2000=10500 > 10000)
    pr2 = check_policy({"amount": 2000, "category": "groceries", "counterparty": "market-1"}, m, 8500)
    assert pr1.passed
    assert not pr2.passed and pr2.reason == "principal_limit_exceeded"
    return "aggregate limit enforced"

def test_envelope_tamper():
    m = Mandate("m-001", 3, "user-1")
    intent = {"amount": 300, "category": "groceries", "counterparty": "market-1"}
    env = Envelope(intent, m.mandate_id, m.version, m.hash())
    original_hash = env.hash()
    # Tamper
    env.intent["amount"] = 9999
    assert env.hash() != original_hash
    return "envelope tamper detected"

def test_revoked_mandate():
    m = Mandate("m-001", 3, "user-1")
    m.revoke()
    pr = check_policy({"amount": 100, "category": "groceries", "counterparty": "market-1"}, m, 0)
    decision = decide(pr, [])
    assert decision.outcome == "Deny" and decision.details == "mandate_revoked"
    return "revoked mandate blocked"

def run():
    tests = [
        test_revocation_window,
        test_pending_mandate_blocked,
        test_aggregate_limit,
        test_envelope_tamper,
        test_revoked_mandate,
    ]
    print("=== Adversarial tests ===\n")
    for t in tests:
        try:
            msg = t()
            print(f"PASS: {msg}")
        except AssertionError as e:
            print(f"FAIL: {t.__name__} — {e}")
        except Exception as e:
            print(f"ERROR: {t.__name__} — {e}")

if __name__ == "__main__":
    run()
