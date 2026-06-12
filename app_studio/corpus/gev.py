"""corpus/gev.py — the Generate→Evaluate→Verify (GEV) scorer for corpus intake.

Two SEPARATE concerns, by doctrine:

  1. score_candidate(artifact) — a DETERMINISTIC, pure-Python scorer. No LLM, no
     I/O, no network. Same input → same output (mirrors proof.compute_dod's
     posture: a pure reduction over recorded fields). It returns:
        {"score": 0.0..10.0, "breakdown": {...}, "license_ok": bool}
     license_ok is a HARD GATE: the license MUST be in LICENSE_WHITELIST
     (permissive only). Anything else — GPL/AGPL/unknown/empty/proprietary —
     sets license_ok=False, which HARD-FAILS promotion regardless of score.

  2. evaluate_doctrine(artifact, llm=...) — the rubric judgment step. The LLM is
     DEPENDENCY-INJECTED (`llm: CompleteFn`), defaulting to the real Ollama Cloud
     call but always mockable in tests. On ANY failure (no key / network / parse)
     it FALLS BACK to a deterministic verdict derived from score_candidate and
     labels `source="deterministic-fallback"` — never a fabricated PASS, never a
     silent failure. The returned verdict's `source` always says which path ran.

The deterministic scorer is the testable core; the LLM rubric is the injected,
mockable adapter. This is the same honesty contract as deviate/llm_extractor.py
(reused pattern, not forked logic).
"""
from __future__ import annotations

import json
import re
from typing import Any, Callable, Optional

# A complete_fn turns (prompt, model) into the model's raw text response —
# the SAME CompleteFn shape as deviate/llm_extractor.CompleteFn (one contract).
CompleteFn = Callable[[str, str], str]

DEFAULT_MODEL = "gpt-oss:120b"

# Permissive licenses ONLY. A license outside this set is a hard promotion block.
# Copyleft (GPL/AGPL/LGPL), unknown, empty, and proprietary all fall through to
# license_ok=False. Matched case-insensitively against a normalized SPDX-ish form.
LICENSE_WHITELIST = frozenset({
    "mit",
    "apache-2.0",
    "bsd-2-clause",
    "bsd-3-clause",
    "isc",
})

# Doctrine verdict vocabulary (EVOLVE GEV loop: Generate→Evaluate→Verify→Promote).
VERDICT_PASS = "PASS_TO_VERIFIER"
VERDICT_LOOP = "LOOP_BACK"
VERDICT_BLOCK = "BLOCK"
_VERDICTS = (VERDICT_PASS, VERDICT_LOOP, VERDICT_BLOCK)


def _normalize_license(license_str: str) -> str:
    """Normalize a license string to a lowercase SPDX-ish token for whitelist match.

    Handles common aliases: 'Apache License 2.0' → 'apache-2.0', 'BSD 3-Clause' →
    'bsd-3-clause', 'The MIT License' → 'mit'. Conservative: anything it can't map
    cleanly stays as-is (and therefore fails the whitelist — fail-closed).
    """
    s = (license_str or "").strip().lower()
    if not s:
        return ""
    # Strip noise words so 'the mit license' → 'mit'.
    s = re.sub(r"\b(the|license|licence|software)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # Common canonicalizations.
    if s in ("mit", "mit/x11"):
        return "mit"
    if s.startswith("apache") and "2" in s:
        return "apache-2.0"
    if s.startswith("isc"):
        return "isc"
    if s.startswith("bsd"):
        if "2" in s:
            return "bsd-2-clause"
        if "3" in s:
            return "bsd-3-clause"
    # Already SPDX-shaped (spaces → hyphens) — e.g. 'gpl-3.0', 'agpl-3.0'.
    return s.replace(" ", "-")


def license_ok(license_str: str) -> bool:
    """True iff the (normalized) license is in the permissive whitelist."""
    return _normalize_license(license_str) in LICENSE_WHITELIST


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def _stars_score(stars: int) -> float:
    """0..1 from stars on a log-ish scale. 0★→0, ~50★→0.5, 1000★+→~1.0."""
    s = max(0, int(stars or 0))
    if s <= 0:
        return 0.0
    import math
    # log10(s+1) / log10(1001) → 1.0 at ~1000 stars.
    return _clamp(math.log10(s + 1) / math.log10(1001), 0.0, 1.0)


def _recency_score(recency_days: Optional[float]) -> float:
    """0..1: fresher = higher. <=30d → 1.0, ~1yr → ~0.5, >3yr → ~0.0."""
    if recency_days is None:
        return 0.5  # unknown → neutral, never a free pass
    d = max(0.0, float(recency_days))
    if d <= 30:
        return 1.0
    # Linear decay to 0 at ~1095 days (3 years).
    return _clamp(1.0 - (d - 30.0) / (1095.0 - 30.0), 0.0, 1.0)


# Weighted criteria (weights sum to 1.0). Each contributes 0..1 * weight,
# scaled ×10 to land the final score in 0..10.
_WEIGHTS = {
    "stars": 0.25,
    "tests_exist": 0.20,
    "readme_quality": 0.20,
    "recency": 0.20,
    "dedup_distance": 0.15,
}


def score_candidate(artifact: dict[str, Any]) -> dict[str, Any]:
    """Deterministic GEV score for a corpus candidate.

    Pure function of the artifact's fields — NO LLM, NO network, NO DB. Returns:
        {"score": float 0..10, "breakdown": {criterion: 0..1}, "license_ok": bool}

    `license_ok` is computed independently of `score`: a high-scoring artifact with
    a non-whitelisted license still gets license_ok=False, which the promotion
    state machine treats as a HARD FAIL (no promotion, regardless of score).
    """
    breakdown = {
        "stars": _stars_score(artifact.get("stars", 0)),
        "tests_exist": 1.0 if artifact.get("tests_exist") else 0.0,
        "readme_quality": _clamp(float(artifact.get("readme_quality", 0.0) or 0.0), 0.0, 1.0),
        "recency": _recency_score(artifact.get("recency_days")),
        "dedup_distance": _clamp(float(artifact.get("dedup_distance", 0.0) or 0.0), 0.0, 1.0),
    }
    weighted = sum(breakdown[k] * _WEIGHTS[k] for k in _WEIGHTS)
    score = round(_clamp(weighted * 10.0, 0.0, 10.0), 4)
    return {
        "score": score,
        "breakdown": breakdown,
        "license_ok": license_ok(artifact.get("license", "")),
    }


# ── doctrine rubric (injected LLM) ───────────────────────────────────────────

def _build_prompt(artifact: dict[str, Any]) -> str:
    summary = {
        "domain": artifact.get("domain"),
        "archetype": artifact.get("archetype"),
        "keywords": artifact.get("keywords"),
        "license": artifact.get("license"),
        "stars": artifact.get("stars"),
        "tests_exist": artifact.get("tests_exist"),
    }
    content = str(artifact.get("content", ""))[:4000]
    return (
        "You are a strict corpus-intake doctrine rubric for a UI-pattern RAG store. "
        "Decide whether this candidate should advance. Return ONLY a JSON object: "
        '{"verdict": one of "PASS_TO_VERIFIER" | "LOOP_BACK" | "BLOCK", '
        '"rationale": "<one sentence>"}.\n\n'
        f"CANDIDATE META: {json.dumps(summary, sort_keys=True)}\n\n"
        f"CANDIDATE CONTENT:\n{content}\n\nJSON:"
    )


def _parse_verdict(raw: str) -> Optional[dict[str, str]]:
    m = re.search(r"\{.*\}", raw or "", re.DOTALL)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except ValueError:
        return None
    v = obj.get("verdict")
    if v not in _VERDICTS:
        return None
    return {"verdict": v, "rationale": str(obj.get("rationale", ""))}


def _deterministic_verdict(artifact: dict[str, Any]) -> str:
    """Fallback verdict derived purely from the deterministic score + license.

    Conservative: a non-whitelisted license is always BLOCK; otherwise PASS at/above
    the promotion threshold, LOOP_BACK in a middle band, BLOCK below.
    """
    from .promotion import PROMOTION_THRESHOLD  # single source of the threshold

    sc = score_candidate(artifact)
    if not sc["license_ok"]:
        return VERDICT_BLOCK
    if sc["score"] >= PROMOTION_THRESHOLD:
        return VERDICT_PASS
    if sc["score"] >= PROMOTION_THRESHOLD - 2.0:
        return VERDICT_LOOP
    return VERDICT_BLOCK


def evaluate_doctrine(
    artifact: dict[str, Any],
    *,
    llm: Optional[CompleteFn] = None,
    model: str = DEFAULT_MODEL,
) -> dict[str, str]:
    """Run the doctrine rubric. The LLM is dependency-injected and mockable.

    Returns {"verdict": <PASS_TO_VERIFIER|LOOP_BACK|BLOCK>, "rationale": str,
             "source": <"llm"|"deterministic-fallback">}.

    On any failure (no llm, raises, or unparseable) it falls back to a
    deterministic verdict and labels source accordingly — never a fabricated PASS.
    """
    fn = llm or _default_llm
    try:
        raw = fn(_build_prompt(artifact), model)
        parsed = _parse_verdict(raw)
        if parsed is not None:
            return {"verdict": parsed["verdict"], "rationale": parsed["rationale"], "source": "llm"}
    except Exception:
        pass
    return {
        "verdict": _deterministic_verdict(artifact),
        "rationale": "deterministic fallback (LLM unavailable or unparseable)",
        "source": "deterministic-fallback",
    }


def _default_llm(prompt: str, model: str) -> str:
    """Real Ollama Cloud call, lazily imported so the deterministic path needs no deps."""
    from ..deviate.llm_extractor import ollama_complete
    return ollama_complete(prompt, model)


__all__ = [
    "CompleteFn",
    "DEFAULT_MODEL",
    "LICENSE_WHITELIST",
    "VERDICT_PASS",
    "VERDICT_LOOP",
    "VERDICT_BLOCK",
    "license_ok",
    "score_candidate",
    "evaluate_doctrine",
]
