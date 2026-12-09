from dataclasses import dataclass
from typing import Literal

@dataclass
class RevocationStatus:
    """Visible status of revocation fixation across three points."""
    user_recorded: bool = False
    gate_seen: bool = False
    channel_confirmed: bool = False

    @property
    def fully_fixed(self) -> bool:
        return self.user_recorded and self.gate_seen and self.channel_confirmed

    def as_string(self) -> str:
        u = "✓" if self.user_recorded else "·"
        g = "✓" if self.gate_seen else "·"
        c = "✓" if self.channel_confirmed else "·"
        state = "FIXED" if self.fully_fixed else "PENDING"
        return f"[{u} user] [{g} gate] [{c} channel] → {state}"

def record_user_revocation(status: RevocationStatus) -> RevocationStatus:
    status.user_recorded = True
    return status

def gate_observes_revocation(status: RevocationStatus) -> RevocationStatus:
    if status.user_recorded:
        status.gate_seen = True
    return status

def channel_confirms_revocation(status: RevocationStatus) -> RevocationStatus:
    if status.gate_seen:
        status.channel_confirmed = True
    return status
