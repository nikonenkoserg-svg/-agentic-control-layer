import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope, Signal
from gate import decide
from channel_sim import execute
from log import AppendOnlyLog, LogEntry

def run_and_log(intent, mandate, principal_spent, log: AppendOnlyLog, signals=None, revocation_at_channel="active"):
    signals = signals or []
    pr = check_policy(intent, mandate, principal_spent)
    env = Envelope(intent=intent, mandate_id=mandate.mandate_id,
                   mandate_version=mandate.version, mandate_hash=mandate.hash(), signals=signals)
    decision = decide(pr, signals)

    channel_result = None
    if decision.outcome in ("Auto-Execute", "Observe"):
        channel_result = execute(env.hash(), revocation_at_channel)

    entry = LogEntry(
        envelope_hash=env.hash(),
        mandate_id=mandate.mandate_id,
        mandate_version=mandate.version,
        policy_passed=pr.passed,
        policy_reason=pr.reason,
        gate_outcome=decision.outcome,
        gate_rule=decision.rule,
        channel_status=channel_result.status if channel_result else None,
        channel_reason=channel_result.reason if channel_result else None,
    )
    log.append(entry)
    return decision.outcome, channel_result.status if channel_result else None

def run():
    log = AppendOnlyLog()
    m = Mandate(mandate_id="m-001", version=3, principal_id="user-1")

    print("=== Logged end-to-end ===\n")

    o1, c1 = run_and_log({"amount": 480, "category": "groceries", "counterparty": "market-1"}, m, 6100, log)
    print(f"1. Clean → {o1} / {c1}")

    o2, c2 = run_and_log({"amount": 400, "category": "groceries", "counterparty": "market-1"}, m, 7000, log,
                         signals=[Signal("dynamics", "high", "spike")])
    print(f"2. High signal → {o2} / {c2}")

    o3, c3 = run_and_log({"amount": 350, "category": "groceries", "counterparty": "market-1"}, m, 6100, log,
                         revocation_at_channel="revoked")
    print(f"3. Revoked at channel → {o3} / {c3}")

    print(f"\nLog entries: {len(log.entries)}")
    print(f"Chain valid: {log.verify_chain()}")
    print(f"Last decision in log: {log.entries[-1].gate_outcome}")

if __name__ == "__main__":
    run()
