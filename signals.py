from typing import List
from envelope import Signal

def generate_signals(intent: dict,
                     recent_tx_count: int = 0,
                     recent_window_minutes: int = 60,
                     remaining_limit_ratio: float = 1.0,
                     counterparty_in_allow: bool = True,
                     dynamics_freq_threshold: int = 4,
                     dynamics_remaining_threshold: float = 0.30) -> List[Signal]:
    """
    Signal generation with configurable thresholds.
    Defaults match the fixed policy: freq >=4 and remaining <30% → high.
    """
    signals = []

    if recent_tx_count >= dynamics_freq_threshold and remaining_limit_ratio < dynamics_remaining_threshold:
        signals.append(Signal(
            source="dynamics",
            level="high",
            reason=f"freq x{recent_tx_count} at {int(remaining_limit_ratio*100)}% remaining"
        ))

    if not counterparty_in_allow:
        signals.append(Signal(
            source="new_counterparty",
            level="medium",
            reason="counterparty not in allow-list"
        ))

    return signals
