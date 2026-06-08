"""persona/phi_gate.py — PHI-leak scan: the healthcare persona's hard-fail gate.

Healthcare Systems Operator card: "PHI-leak scan (HARD FAIL) ... never exposes PHI ... PHI never
leaves LAN." This is a deterministic detector for protected health identifiers (HIPAA Safe Harbor
direct identifiers) that returns a delivery gate result. Feed its result into deliver() — a PHI
hit blocks the delivery (GateNotPassed), never ships.

Deterministic + conservative: catches the structured direct identifiers (SSN, MRN, phone, email,
DOB, member/policy ids). It is a guardrail, not a substitute for full de-identification — it fails
CLOSED (any hit blocks); false positives are safer than a leak.
"""
from __future__ import annotations

import re

GATE_NAME = "phi_leak_scan"

# HIPAA Safe Harbor direct-identifier signatures (structured, deterministic).
_PHI_PATTERNS: dict[str, re.Pattern[str]] = {
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "mrn": re.compile(r"\bMRN[:#]?\s*\d{5,}\b", re.I),
    "phone": re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "dob": re.compile(r"\b(?:DOB|date of birth)[:\s]+\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", re.I),
    "member_id": re.compile(r"\b(?:member|policy|subscriber)\s*(?:id|#|number)[:\s]*\w{6,}\b", re.I),
}


def phi_scan(text: str) -> list[tuple[str, str]]:
    """Return [(identifier_kind, matched_text), ...] for every PHI hit found (empty == clean)."""
    hits: list[tuple[str, str]] = []
    for kind, pat in _PHI_PATTERNS.items():
        for m in pat.finditer(text or ""):
            hits.append((kind, m.group(0)))
    return hits


def phi_leak_gate(text: str) -> tuple[str, bool]:
    """A deliver()-compatible gate result: (GATE_NAME, ok). ok is False if ANY PHI is present."""
    return (GATE_NAME, len(phi_scan(text)) == 0)
