import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope
from gate import decide
from signals import generate_signals
from channel_sim import execute
from log import AppendOnlyLog, LogEntry

def demo():
    print("=== Full reference implementation demo ===\n")
    log = AppendOnlyLog()
    m = Mandate(mandate_id="m-001", version=3, principal_id="user-1")
    print(f"Mandate {m.mandate_id} v{m.version} | status={m.status} | hash={m.hash()[:12]}...")

    scenarios = [
        {
            "name": "Clean groceries",
            "intent": {"amount": 420, "category": "groceries", "counterparty": "market-1", "agent_id": "shop"},
            "spent": 5800,
            "recent": 1,
            "remaining_ratio": 0.42,
            "in_allow": True,
            "revocation": "active"
        },
        {
            "name": "Dynamics spike",
            "intent": {"amount": 380, "category": "groceries", "counterparty": "market-1", "agent_id": "shop"},
            "spent": 7800,
            "recent": 5,
            "remaining_ratio": 0.22,
            "in_allow": True,
            "revocation": "active"
        },
        {
            "name": "New counterparty",
            "intent": {"amount": 190, "category": "groceries", "counterparty": "local-cafe", "agent_id": "shop"},
            "spent": 6000,
            "recent": 0,
            "remaining_ratio": 0.40,
            "in_allow": False,
            "revocation": "active"
        },
        {
            "name": "Revoked at channel",
            "intent": {"amount": 250, "category": "subscriptions", "counterparty": "netflix", "agent_id": "sub"},
            "spent": 6100,
            "recent": 0,
            "remaining_ratio": 0.39,
            "in_allow": True,
            "revocation": "revoked"
        },
    ]

    for i, s in enumerate(scenarios, 1):
        sigs = generate_signals(s["intent"], s["recent"], 60, s["remaining_ratio"], s["in_allow"])
        pr = check_policy(s["intent"], m, s["spent"])
        env = Envelope(s["intent"], m.mandate_id, m.version, m.hash(), sigs)
        decision = decide(pr, sigs)

        channel = None
        if decision.outcome in ("Auto-Execute", "Observe"):
            channel = execute(env.hash(), s["revocation"])

        entry = LogEntry(
            envelope_hash=env.hash(),
            mandate_id=m.mandate_id,
            mandate_version=m.version,
            policy_passed=pr.passed,
            policy_reason=pr.reason,
            gate_outcome=decision.outcome,
            gate_rule=decision.rule,
            channel_status=channel.status if channel else None,
            channel_reason=channel.reason if channel else None,
        )
        log.append(entry)

        ch_status = channel.status if channel else "—"
        print(f"{i}. {s['name']}: {decision.outcome:12} | channel: {ch_status:8} | signals: {len(sigs)}")

    print(f"\nLog entries: {len(log.entries)} | chain valid: {log.verify_chain()}")

if __name__ == "__main__":
    demo()
