from dataclasses import dataclass, field
from typing import Literal, Optional, List
import hashlib
import json
from datetime import datetime

@dataclass
class Signal:
    source: str
    level: Literal["low", "medium", "high"]
    reason: str

@dataclass
class Envelope:
    intent: dict
    mandate_id: str
    mandate_version: int
    mandate_hash: str
    signals: List[Signal] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return {
            "intent": self.intent,
            "mandate_id": self.mandate_id,
            "mandate_version": self.mandate_version,
            "mandate_hash": self.mandate_hash,
            "signals": [{"source": s.source, "level": s.level, "reason": s.reason} for s in self.signals],
            "created_at": self.created_at,
        }

    def hash(self) -> str:
        return hashlib.sha256(json.dumps(self.to_dict(), sort_keys=True).encode()).hexdigest()
