from dataclasses import dataclass
from typing import Literal, Optional

@dataclass
class ChannelResult:
    status: Literal["accepted", "rejected"]
    reason: Optional[str] = None
    revocation_checked: bool = False

def execute(envelope_hash: str, 
            current_revocation_status: str,
            force_reject_reason: Optional[str] = None) -> ChannelResult:
    """
    Simulator of the licensed execution channel.
    Must check revocation status before accepting.
    """
    if force_reject_reason:
        return ChannelResult("rejected", force_reject_reason, revocation_checked=True)

    if current_revocation_status == "revoked":
        return ChannelResult("rejected", "mandate_revoked", revocation_checked=True)

    # In a real channel this would also move money.
    return ChannelResult("accepted", revocation_checked=True)
