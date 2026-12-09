from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import json
import hashlib

@dataclass
class LogEntry:
    envelope_hash: str
    mandate_id: str
    mandate_version: int
    policy_passed: bool
    policy_reason: Optional[str]
    gate_outcome: str
    gate_rule: str
    channel_status: Optional[str]
    channel_reason: Optional[str]
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return {
            "envelope_hash": self.envelope_hash,
            "mandate_id": self.mandate_id,
            "mandate_version": self.mandate_version,
            "policy_passed": self.policy_passed,
            "policy_reason": self.policy_reason,
            "gate_outcome": self.gate_outcome,
            "gate_rule": self.gate_rule,
            "channel_status": self.channel_status,
            "channel_reason": self.channel_reason,
            "timestamp": self.timestamp,
        }

class AppendOnlyLog:
    def __init__(self):
        self.entries: List[LogEntry] = []
        self._last_hash: Optional[str] = None

    def append(self, entry: LogEntry) -> str:
        # Chain hashes so past cannot be silently changed
        payload = json.dumps(entry.to_dict(), sort_keys=True)
        if self._last_hash:
            payload = self._last_hash + payload
        entry_hash = hashlib.sha256(payload.encode()).hexdigest()
        self.entries.append(entry)
        self._last_hash = entry_hash
        return entry_hash

    def verify_chain(self) -> bool:
        if not self.entries:
            return True
        prev = None
        for e in self.entries:
            payload = json.dumps(e.to_dict(), sort_keys=True)
            if prev:
                payload = prev + payload
            current = hashlib.sha256(payload.encode()).hexdigest()
            prev = current
        return prev == self._last_hash
