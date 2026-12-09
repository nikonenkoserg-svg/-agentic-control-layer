import sys
sys.path.append("/workspace/artifacts/control_layer")

from mandate import Mandate
from policy import check_policy
from envelope import Envelope, Signal
from gate import decide
from channel_sim import execute

def full_flow(intent, mandate, principal_spent, signals=None, action_props=None, revocation_at_channel="active"):
    signals = signals or []
    pr = check_policy(intent, mandate, principal_spent)
    env = Envelope(
        intent=intent,
        mandate_id=mandate.mandate_id,
        mandate_version=mandate.version,
        mandate_hash=mandate.hash(),
        signals=signals
    )
    decision = decide(pr, signals, action_props)

    channel_result = None
    if decision.outcome in ("Auto-Execute", "Observe"):
        channel_result = execute(env.hash(), revocation_at_channel)

    return {
        "policy": pr,
        "decision": decision,
        "envelope_hash": env.hash()[:16],
        "channel": channel_result
    }

def run():
    m = Mandate(mandate_id="m-001", version=3, principal_id="user-1")
    print("=== End-to-end with channel ===\n")

    # 1. Clean success
    r = full_flow(
        {"amount": 480, "category": "groceries", "counterparty": "market-1"},
        m, 6100
    )
    print(f"1. Clean: {r['decision'].outcome} → channel: {r['channel'].status if r['channel'] else '—'}")

    # 2. High signal → no channel call
    r = full_flow(
        {"amount": 400, "category": "groceries", "counterparty": "market-1"},
        m, 7000,
        signals=[Signal("dynamics", "high", "freq spike")]
    )
    print(f"2. High signal: {r['decision'].outcome} → channel called: {r['channel'] is not None}")

    # 3. Revocation between Gate and channel
    r = full_flow(
        {"amount": 350, "category": "groceries", "counterparty": "market-1"},
        m, 6100,
        revocation_at_channel="revoked"
    )
    print(f"3. Revoked at channel: {r['decision'].outcome} → channel: {r['channel'].status} ({r['channel'].reason})")

    # 4. Policy deny
    r = full_flow(
        {"amount": 9000, "category": "groceries", "counterparty": "market-1"},
        m, 6100
    )
    print(f"4. Over limit: {r['decision'].outcome} ({r['decision'].details})")

if __name__ == "__main__":
    run()
