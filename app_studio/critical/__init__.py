"""Critical-Must-Work Set — every mission names 3-5 capabilities that ABSOLUTELY must work,
each with a verification, and the build cannot seal a ProofPacket unless all are GREEN.

The verified-not-counted law focused on what must not fail. Declared in the SpecPacket,
proven in the ProofPacket, enforced by the v1000 harness."""
from .critical_set import (
    DEFAULT_MAX,
    DEFAULT_MIN,
    CriticalCapability,
    CriticalResult,
    GateResult,
    check_declared,
    check_sealed,
    critical_set_gate,
)

__all__ = [
    "CriticalCapability", "CriticalResult", "GateResult",
    "check_declared", "check_sealed", "critical_set_gate",
    "DEFAULT_MIN", "DEFAULT_MAX",
]
