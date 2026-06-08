"""deviate/score_text.py — run the DES over raw TEXT (deterministic, no LLM).

`run_des` scores feature dicts; this lets it score a raw artifact directly. For each soft engine in
the mode, the deterministic extractor (`text_features`) produces that engine's exact features from the
text, so the full Cognitive + Nature pipeline runs on real prose. Physics state gates need STRUCTURAL
state features (tunneling barrier, Bell S, fine-tuning ratio) that lexical extraction cannot honestly
infer, so they are scored only against any `state_features` the caller supplies — never fabricated
from text. (Spec §6's live-LLM adapter is the future upgrade for richer feature inference; this is the
deterministic floor that works today and is reproducible.)

Result: the same DESResult as `run_des`, plus the extracted features, so a reviewer can audit exactly
what was measured.
"""
from __future__ import annotations

from typing import Any, Optional

from .engines.registry import resolve_engines
from .orchestrator import DESResult, run_des
from .text_features import extract_features


def features_from_text(text: str, mode: str = "doctrine",
                       state_features: Optional[dict[str, dict[str, float]]] = None
                       ) -> dict[str, dict[str, float]]:
    """Build the features_by_engine map run_des wants, extracting each soft engine's features from the
    text. Physics engines get only explicitly-supplied state features (lexical extraction can't infer
    physical-state invariants honestly)."""
    by_engine: dict[str, dict[str, float]] = {}
    for engine in resolve_engines(mode):
        if engine.raw_fn is not None and getattr(engine.raw_fn, "feature_names", None):
            by_engine[engine.name] = extract_features(text, list(engine.raw_fn.feature_names))
        elif engine.hard_gate is not None and state_features and engine.name in state_features:
            by_engine[engine.name] = state_features[engine.name]
    return by_engine


def score_text(text: str, *, mission_id: Optional[str] = None, tier: str = "client",
               mode: str = "doctrine", patent_verdict: str = "not_required",
               state_features: Optional[dict[str, dict[str, float]]] = None) -> dict[str, Any]:
    """Score a raw artifact through the DES. Returns the DESResult dict plus the extracted features
    (audit trail) and an honest note about physics coverage."""
    by_engine = features_from_text(text, mode=mode, state_features=state_features)
    res: DESResult = run_des(by_engine, mission_id=mission_id, tier=tier, mode=mode,
                             patent_verdict=patent_verdict)
    out = res.to_dict()
    out["extractedFeatures"] = by_engine
    out["physicsNote"] = ("physics state gates scored only on supplied state_features; "
                          "lexical extraction does not infer state invariants")
    return out


__all__ = ["features_from_text", "score_text"]
