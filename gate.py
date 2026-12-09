from dataclasses import dataclass
from typing import Literal, List, Optional
from policy import PolicyResult
from envelope import Signal

@dataclass
class GateDecision:
    outcome: Literal["Auto-Execute", "Observe", "Escalate", "Deny"]
    rule: str
    details: Optional[str] = None

def decide(policy_result: PolicyResult,
           signals: List[Signal],
           action_properties: dict = None) -> GateDecision:
    """
    Deterministic Decision Gate.
    Rules applied top-down.
    action_properties may contain: reversible (bool), materiality ("low"|"high")
    """
    action_properties = action_properties or {}

    # 1. Hard fails from policy
    if not policy_result.passed:
        return GateDecision("Deny", "policy_fail", policy_result.reason)

    # 2. High signals
    high_signals = [s for s in signals if s.level == "high"]
    if high_signals:
        return GateDecision("Escalate", "high_signal", high_signals[0].reason)

    # 3. Calibration: irreversible + high materiality lowers threshold
    if action_properties.get("reversible") is False and action_properties.get("materiality") == "high":
        return GateDecision("Escalate", "calibration_irreversible_high_materiality")

    # 4. Medium signals
    medium_signals = [s for s in signals if s.level == "medium"]
    if medium_signals:
        return GateDecision("Observe", "medium_signal", medium_signals[0].reason)

    # 5. Clean
    return GateDecision("Auto-Execute", "clean")
