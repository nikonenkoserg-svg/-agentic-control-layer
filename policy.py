from dataclasses import dataclass
from typing import Optional
from mandate import Mandate

@dataclass
class PolicyResult:
    passed: bool
    reason: Optional[str] = None

def check_policy(intent: dict, mandate: Mandate, principal_spent: float) -> PolicyResult:
    """
    Deterministic Local Policy Check.
    intent keys expected: amount, currency, category, counterparty, agent_id
    """
    if mandate.status == "revoked":
        return PolicyResult(False, "mandate_revoked")

    if mandate.status == "pending_confirmation":
        return PolicyResult(False, "mandate_pending_confirmation")

    amount = float(intent.get("amount", 0))
    if amount > mandate.limits.get("max_amount_per_tx", 0):
        return PolicyResult(False, "exceeds_max_per_tx")

    if principal_spent + amount > mandate.limits.get("max_amount_per_period", 0):
        return PolicyResult(False, "principal_limit_exceeded")

    category = intent.get("category")
    if category and category not in mandate.allow.get("categories", []):
        return PolicyResult(False, "category_not_allowed")

    counterparty = intent.get("counterparty")
    allowed_cps = mandate.allow.get("counterparties", [])
    if counterparty and allowed_cps and counterparty not in allowed_cps:
        # New counterparty is not a hard fail here; it becomes a signal later.
        # Hard fail only if explicitly denied (empty list means deny all except listed).
        pass

    return PolicyResult(True)
