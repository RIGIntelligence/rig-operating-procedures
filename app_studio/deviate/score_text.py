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

from collections.abc import Callable
from typing import Any

from .engines.registry import resolve_engines
from .orchestrator import DESResult, run_des
from .text_features import extract_features


def features_from_text(text: str, mode: str = "doctrine",
                       state_features: dict[str, dict[str, float]] | None = None,
                       *, complete_fn: Callable[[str, str], str] | None = None,
                       use_llm: bool = False) -> tuple[dict[str, dict[str, float]], str]:
    """Build the features_by_engine map run_des wants, extracting each soft engine's features from the
    text. With use_llm (or an injected complete_fn) the LLM extractor scores features (honest fallback
    to the deterministic proxy on any failure); otherwise the deterministic extractor is used. Physics
    engines get only explicitly-supplied state features. Returns (map, source)."""
    sources: set[str] = set()
    by_engine: dict[str, dict[str, float]] = {}
    llm = use_llm or complete_fn is not None
    if llm:
        from .llm_extractor import llm_extract_features
    for engine in resolve_engines(mode):
        names = getattr(engine.raw_fn, "feature_names", None) if engine.raw_fn is not None else None
        if names:
            if llm:
                feats, src = llm_extract_features(text, list(names), complete_fn=complete_fn)
                sources.add(src)
            else:
                feats, src = extract_features(text, list(names)), "deterministic"
                sources.add(src)
            by_engine[engine.name] = feats
        elif engine.hard_gate is not None and state_features and engine.name in state_features:
            by_engine[engine.name] = state_features[engine.name]
    source = "llm" if sources == {"llm"} else ("deterministic" if sources <= {"deterministic"}
                                               else "mixed(llm+deterministic-fallback)")
    return by_engine, source


def score_text(text: str, *, mission_id: str | None = None, tier: str = "client",
               mode: str = "doctrine", patent_verdict: str = "not_required",
               state_features: dict[str, dict[str, float]] | None = None,
               complete_fn: Callable[[str, str], str] | None = None,
               use_llm: bool = False) -> dict[str, Any]:
    """Score a raw artifact through the DES. Returns the DESResult dict plus the extracted features
    (audit trail), the extraction SOURCE (deterministic / llm / fallback), and a physics-coverage note."""
    by_engine, source = features_from_text(text, mode=mode, state_features=state_features,
                                           complete_fn=complete_fn, use_llm=use_llm)
    res: DESResult = run_des(by_engine, mission_id=mission_id, tier=tier, mode=mode,
                             patent_verdict=patent_verdict)
    out = res.to_dict()
    out["extractedFeatures"] = by_engine
    out["extractionSource"] = source
    out["physicsNote"] = ("physics state gates scored only on supplied state_features; "
                          "extraction does not infer state invariants")
    return out


__all__ = ["features_from_text", "score_text"]
