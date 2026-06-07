"""energy/baseline.py — the FROZEN, VERSIONED energy baseline (Calibration v2 §6).

Card §6: "freeze a versioned baseline snapshot tied to the commit range that produced it …
too little history for a rolling window; rolling-window recalibration + drift detection later."
So the baseline is computed ONCE (deterministically) and frozen to `baseline_v1.json`; the gate
reads the frozen file, never re-derives at gate time (which would risk silent loosening).

HONESTY (no fabricated history): the baseline counts are REAL and replayable — derived by
running the deterministic, offline `spec_parser` over a fixed corpus of representative app-spec
strings (the same kind used in the generator regression). For each spec we record genuine
counts: pages, components, integrations. `n` is stated exactly; it is small, so per card §5–6
the gate's PRIMARY hard block is the factor-k-over-baseline-max cutoff (robust at any n), with
the fitted-distribution tail probability as the refining signal. We do NOT claim a 22-commit
gate history we don't have.

`freeze_baseline()` regenerates the JSON deterministically; `load_baseline()` reads the frozen
snapshot. A content hash binds the snapshot so tampering/loosening is detectable.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from ..proof import _canonical_json  # REUSE the one canonical form for the freeze hash
from .calibration import fit_counts, is_constant_feature

BASELINE_VERSION = "energy-baseline/v1"
BASELINE_REL = "baseline_v1.json"

# Fixed corpus of REAL representative app-spec strings. Replayable: parse each with spec_parser
# to get genuine counts. (Editing this corpus = a new baseline version + re-freeze, by design.)
BASELINE_CORPUS: tuple[str, ...] = (
    "A task tracker with a Dashboard page and a Tasks page.",
    "A single-page contact form app called LeadGrab.",
    "A kanban board with a Board page and a Settings page. Uses auth.",
    "A notes app with a Notes page and a Tags page. Uses supabase.",
    "A CRM with a Contacts page, a Deals page, and a Reports page. Uses auth and stripe.",
    "A blog with a Home page and a Post page.",
    "An expense tracker with a Dashboard, an Expenses page, and a Budgets page. Uses supabase.",
    "A booking app with a Calendar page and a Bookings page. Uses auth.",
    "A portfolio site with a Home page, an About page, and a Projects page.",
    "A help desk with a Tickets page, a Inbox page, and a Settings page. Uses auth.",
    "A recipe app with a Recipes page and a Favorites page.",
    "A storefront with a Catalog page, a Cart page, and a Checkout page. Uses stripe.",
)

# Count features extracted per spec (the scored inputs). Booleans (auth/stripe) are NOT here —
# they are hard rules in gate.py (card §4).
COUNT_FEATURES = ("pages", "components", "integrations")


def _counts_for_spec(spec_text: str) -> dict[str, int]:
    from ..agents.spec_parser import parse

    spec = parse(spec_text)
    return {
        "pages": len(spec.pages),
        "components": len(spec.components),
        "integrations": len(spec.integrations),
    }


def compute_baseline() -> dict[str, Any]:
    """Deterministically derive the baseline from the corpus. Pure: same corpus → same JSON."""
    per_feature: dict[str, list[int]] = {f: [] for f in COUNT_FEATURES}
    for spec_text in BASELINE_CORPUS:
        counts = _counts_for_spec(spec_text)
        for f in COUNT_FEATURES:
            per_feature[f].append(counts[f])

    features: dict[str, Any] = {}
    dropped: list[str] = []
    for f, vals in per_feature.items():
        if is_constant_feature(vals):  # card §4: drop constant features, do not epsilon-floor
            dropped.append(f)
            continue
        fit = fit_counts(vals)
        features[f] = {
            "samples": vals,
            "n": len(vals),
            "max": max(vals),
            "model": fit.model,
            "mean": round(fit.mean, 6),
            "var": round(fit.var, 6),
            "r": (round(fit.r, 6) if fit.r is not None else None),
            "p": (round(fit.p, 6) if fit.p is not None else None),
        }

    body = {
        "version": BASELINE_VERSION,
        "provenance": "spec_parser replay over BASELINE_CORPUS (deterministic, offline)",
        "n": len(BASELINE_CORPUS),
        "small_n_note": (
            "n is small; per Calibration v2 §5-6 the PRIMARY hard block is factor-k-over-max "
            "(robust at any n); tail-probability refines. Rolling-window recalibration deferred."
        ),
        "count_features": list(COUNT_FEATURES),
        "dropped_constant_features": dropped,
        "features": features,
    }
    body["content_sha256"] = hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()
    return body


def baseline_path() -> Path:
    return Path(__file__).resolve().parent / BASELINE_REL


def freeze_baseline(path: Path | None = None) -> Path:
    """Write the frozen snapshot. Run intentionally to (re)freeze a versioned baseline."""
    out = path or baseline_path()
    body = compute_baseline()
    out.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    return out


def load_baseline(path: Path | None = None) -> dict[str, Any]:
    """Read the frozen snapshot and verify its content hash (tamper/loosening → raises)."""
    p = path or baseline_path()
    body = json.loads(p.read_text(encoding="utf-8"))
    stored = body.get("content_sha256")
    minus = {k: v for k, v in body.items() if k != "content_sha256"}
    recomputed = hashlib.sha256(_canonical_json(minus).encode("utf-8")).hexdigest()
    if stored != recomputed:
        raise ValueError("energy baseline content hash mismatch — frozen snapshot tampered")
    return body


__all__ = [
    "BASELINE_VERSION", "BASELINE_CORPUS", "COUNT_FEATURES",
    "compute_baseline", "freeze_baseline", "load_baseline", "baseline_path",
]
