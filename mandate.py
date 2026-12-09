from dataclasses import dataclass, field
from typing import Literal, Optional
from datetime import datetime, timedelta
import hashlib
import json

@dataclass
class Mandate:
    mandate_id: str
    version: int
    principal_id: str
    status: Literal["active", "pending_confirmation", "revoked"] = "active"
    limits: dict = field(default_factory=lambda: {
        "max_amount_per_tx": 3000.0,
        "max_amount_per_period": 10000.0,
        "max_tx_count_per_period": 20
    })
    allow: dict = field(default_factory=lambda: {
        "categories": ["groceries", "subscriptions"],
        "counterparties": ["market-1", "netflix"]
    })
    valid_until: Optional[datetime] = None
    pending_since: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "mandate_id": self.mandate_id,
            "version": self.version,
            "principal_id": self.principal_id,
            "status": self.status,
            "limits": self.limits,
            "allow": self.allow,
        }

    def hash(self) -> str:
        return hashlib.sha256(json.dumps(self.to_dict(), sort_keys=True).encode()).hexdigest()

    def revoke(self):
        self.status = "revoked"

    def propose_weakening(self, new_limits: dict = None, new_allow: dict = None) -> "Mandate":
        """Returns a new pending version. Old one stays active until confirmed."""
        new = Mandate(
            mandate_id=self.mandate_id,
            version=self.version + 1,
            principal_id=self.principal_id,
            status="pending_confirmation",
            limits=new_limits or self.limits,
            allow=new_allow or self.allow,
            pending_since=datetime.utcnow()
        )
        return new

    def is_pending_expired(self, hours: int = 48) -> bool:
        if self.status != "pending_confirmation" or not self.pending_since:
            return False
        return datetime.utcnow() - self.pending_since > timedelta(hours=hours)
