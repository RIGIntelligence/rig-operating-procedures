"""deviate/baseline_corpus.py — build a REAL per-engine baseline corpus (Spec §7).

Replaces the single synthetic `GENERIC_BASELINE` tuple with per-engine baselines DERIVED from real
generic artifacts: ten authentic generic-text exemplars (Spec §7's ten generic types) are scored
through each engine's actual raw formula via the deterministic text extractor. The resulting
distribution of raw scores per engine IS its baseline — the 0σ "generic median" is now measured from
real generic prose, reproducibly, not typed by hand.

`build_corpus()` → {engine_name: [10 raw scores]}; `freeze_corpus(path)` writes the versioned frozen
snapshot; `load_corpus(path)` reads it. The registry consumes this when present (else falls back to
the synthetic anchor, honestly flagged). Deterministic: same exemplars + same extractor → same corpus.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional

from .engines.registry import ALL_ENGINES
from .text_features import extract_features

# Package-relative default so the corpus resolves identically from any working directory or an
# installed wheel (mirrors engines/registry.py). Override per-run with the RIG_CORPUS_PATH env var —
# used by cron sandboxes and tests so a recalibration never writes to the git-tracked baseline.
_DEFAULT_CORPUS_PATH = Path(__file__).resolve().parent / "baselines" / "corpus_v1.json"


def corpus_path(path: str | Path | None = None) -> Path:
    """Resolve the corpus file path: explicit arg > RIG_CORPUS_PATH env > package default."""
    if path is not None:
        return Path(path)
    env = os.environ.get("RIG_CORPUS_PATH")
    return Path(env) if env else _DEFAULT_CORPUS_PATH


# Back-compat module constant (absolute string form of the package default).
CORPUS_PATH = str(_DEFAULT_CORPUS_PATH)

# Spec §7 — the ten generic baseline types, as authentic generic prose. These are REAL generic
# artifacts (the kind RIG exists to beat); scoring them deterministically yields the generic median.
GENERIC_EXEMPLARS: dict[str, str] = {
    "generic_gpt": (
        "To improve your business, you should leverage cutting-edge solutions that empower your team "
        "and unlock new opportunities. By embracing innovative strategies, organizations can transform "
        "their workflow and scale effortlessly. Get started today to take it to the next level."),
    "consultant": (
        "Our holistic framework drives growth by aligning stakeholders around best-in-class practices. "
        "We recommend a phased approach that streamlines operations and maximizes value-add across the "
        "ecosystem. This will position you for sustainable, world-class outcomes."),
    "saas_landing": (
        "The all-in-one platform to supercharge your productivity. Seamless integrations, robust "
        "analytics, and an intuitive interface. Trusted by thousands of teams. Start your free trial "
        "and transform the way you work. Book a demo to learn more."),
    "seo_blog": (
        "In today's fast-paced world, staying ahead is more important than ever. In this article we "
        "will explore the top ten tips to boost your results. First, it is important to understand the "
        "basics. Generally, experts agree that consistency is key. Read on to learn more."),
    "generic_expert": (
        "There are many factors to consider. It depends on your specific situation, but generally a "
        "balanced approach tends to work best. You might want to consult a professional. Ultimately, "
        "the right choice varies from case to case and there is no one-size-fits-all answer."),
    "corporate": (
        "We are committed to delivering excellence and driving value for our stakeholders. Through our "
        "robust governance and customer-centric culture, we continue to innovate and elevate the "
        "industry standard while maintaining operational rigor and a relentless focus on quality."),
    "linkedin_thought": (
        "Here's an unpopular opinion that might just change your perspective. Success isn't about "
        "working harder, it's about working smarter. Agree? The best leaders empower their teams. "
        "Drop a comment below and let's start a conversation. Repost if this resonated."),
    "best_practice": (
        "Industry best practice suggests following the established framework. Always validate your "
        "inputs, document your process, and review regularly. Adhering to these guidelines will "
        "generally ensure a smooth and compliant implementation across most environments."),
    "generic_designer": (
        "A clean, modern, minimal aesthetic with plenty of whitespace creates an intuitive and "
        "delightful user experience. We focus on simplicity and elegance to craft beautiful interfaces "
        "that users love, ensuring a seamless and engaging journey throughout."),
    "generic_agent": (
        "I can help you with that. Let me break this down into a few simple steps. First, we'll gather "
        "the requirements. Then, we'll implement the solution. Finally, we'll review the results. Let "
        "me know if you'd like me to proceed and I'll get started right away."),
}


def _engine_feature_names(engine) -> list[str]:
    fn = getattr(engine, "raw_fn", None)
    names = getattr(fn, "feature_names", None)
    return list(names) if names else []


def build_corpus(exemplars: Optional[dict[str, str]] = None) -> dict[str, list[float]]:
    """Score every soft engine's raw formula over each generic exemplar → its baseline distribution."""
    texts = exemplars if exemplars is not None else GENERIC_EXEMPLARS
    corpus: dict[str, list[float]] = {}
    for engine in ALL_ENGINES:
        names = _engine_feature_names(engine)
        if not names or engine.raw_fn is None:        # physics gates have no raw formula
            continue
        scores: list[float] = []
        for text in texts.values():
            feats = extract_features(text, names)
            scores.append(round(engine.raw_fn(feats), 4))
        corpus[engine.name] = scores
    return corpus


def freeze_corpus(path: str | Path | None = None) -> dict[str, Any]:
    corpus = build_corpus()
    snapshot = {"version": "corpus_v1", "exemplarTypes": list(GENERIC_EXEMPLARS.keys()),
                "nPerEngine": len(GENERIC_EXEMPLARS), "engines": corpus,
                "note": "deterministic: generic exemplars scored through each engine's raw formula via "
                        "text_features (lexical proxy). Reproducible; recompute to refresh."}
    p = corpus_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return snapshot


def load_corpus(path: str | Path | None = None) -> Optional[dict[str, list[float]]]:
    p = corpus_path(path)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("engines")
    except (ValueError, OSError):
        return None


def baseline_for(engine_name: str, path: str | Path | None = None) -> Optional[tuple[float, ...]]:
    corpus = load_corpus(path)
    if corpus and engine_name in corpus and corpus[engine_name]:
        return tuple(corpus[engine_name])
    return None


__all__ = ["CORPUS_PATH", "corpus_path", "GENERIC_EXEMPLARS", "build_corpus", "freeze_corpus",
           "load_corpus", "baseline_for"]
