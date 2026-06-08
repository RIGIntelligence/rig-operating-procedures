"""deviate/text_features.py — DETERMINISTIC feature extraction from real text (no LLM, no AI).

The DES engines score feature dicts; until now those dicts came only from a caller. This extractor
produces them from raw TEXT deterministically, so a baseline corpus can be built from REAL generic
artifacts (Spec §7) rather than hand-typed numbers. It measures lexical/structural properties of the
text and maps each engine feature name to one of them by polarity. Heuristic and documented — a
lexical proxy, not an LLM judgment — but real (the numbers come from the text, reproducibly).

Honesty: features not explicitly mapped fall back to a NEUTRAL value derived from the text's overall
specificity, so a generic text lands near the generic median and a specific/mechanistic one rises —
which is exactly what a baseline corpus needs to capture.
"""
from __future__ import annotations

import re
from typing import Any

DIRECT, INVERSE = "direct", "inverse"

# Generic-LLM tells (Spec §11 banned phrasing) — high density ⇒ generic.
_CLICHES = (
    "unlock", "transform", "seamless", "scale effortlessly", "get started", "learn more",
    "book a demo", "leverage", "synergy", "best-in-class", "cutting-edge", "game-changer",
    "robust", "empower", "elevate", "streamline", "next-level", "world-class", "innovative",
    "revolutionize", "supercharge", "drive growth", "unlock the power", "take it to the next level",
)
_CAUSAL = ("because", "therefore", "which causes", "leads to", "results in", "so that", "due to",
           "as a result", "consequently", "drives", "feedback", "if ", "then ", "when ")
_HEDGE = ("might", "perhaps", "generally", "typically", "often", "could", "may ", "tends to",
          "in many cases", "arguably", "somewhat", "fairly")
_SOURCE = ("http://", "https://", "according to", "et al", "study", "data shows", "measured",
           "[", "doi", "source:", "evidence")
_EMOTION = ("fear", "urgent", "love", "hate", "crisis", "breakthrough", "stunning", "shocking",
            "desire", "pain", "win", "lose", "risk", "dream")
_JARGON = ("paradigm", "holistic", "ecosystem", "bandwidth", "actionable", "deliverable",
           "stakeholder", "value-add", "circle back", "low-hanging fruit")


def _density(text_l: str, words: int, terms) -> float:
    """Occurrences per 100 words, clamped to 0–100."""
    hits = sum(text_l.count(t) for t in terms)
    return max(0.0, min(100.0, (hits / max(words, 1)) * 100.0 * 6))


def properties(text: str) -> dict[str, float]:
    """Deterministic 0–100 text properties (the proxy substrate)."""
    text_l = text.lower()
    words = max(len(re.findall(r"\w+", text)), 1)
    digits = len(re.findall(r"\d", text))
    caps = len(re.findall(r"\b[A-Z][a-zA-Z]+", text))            # proper-noun-ish tokens
    units = len(re.findall(r"\b\d+\s?(?:%|ms|s|kb|mb|gb|x|px|hrs?|days?|usd|\$)", text_l))
    list_markers = text.count("\n- ") + text.count("\n* ") + len(re.findall(r"\n\d+\.", text))

    specificity = max(0.0, min(100.0, ((digits + caps + units * 3) / words) * 100.0 * 4))
    return {
        "generic": _density(text_l, words, _CLICHES),
        "causal": _density(text_l, words, _CAUSAL),
        "specificity": specificity,
        "hedge": _density(text_l, words, _HEDGE),
        "source": _density(text_l, words, _SOURCE),
        "question": max(0.0, min(100.0, text.count("?") / max(words, 1) * 100.0 * 20)),
        "emotion": _density(text_l, words, _EMOTION),
        "structure": max(0.0, min(100.0, list_markers / max(words, 1) * 100.0 * 40)),
        "jargon": _density(text_l, words, _JARGON),
    }


# Feature-name → (property, polarity). Keyword-classified; everything else falls back to specificity.
def _classify(feature: str) -> tuple[str, str]:
    f = feature.lower()
    if any(k in f for k in ("cliche", "genericcenter", "conventionbreak", "compressibility",
                            "nontemplate", "copyresist", "uniquestructure", "antislop", "median")):
        return "generic", INVERSE          # generic text scores LOW here
    if any(k in f for k in ("causal", "feedback", "mechanism", "constraint", "failuremode")):
        return "causal", DIRECT
    if any(k in f for k in ("evidence", "source", "verifiab", "reliab", "groundedness", "falsifia",
                            "claimsource", "traceab")):
        return "source", DIRECT
    if any(k in f for k in ("specific", "concrete", "quantif", "namedentit", "identityspec",
                            "operationalspec", "irreduciblespec")):
        return "specificity", DIRECT
    if any(k in f for k in ("openloop", "tension", "returndesire", "unresolved", "question", "callback")):
        return "question", DIRECT
    if any(k in f for k in ("emotion", "salience", "voltage", "stakes", "desire", "felt", "affect")):
        return "emotion", DIRECT
    if any(k in f for k in ("hierarchy", "signal", "noise", "discrimin", "compressionwithoutloss")):
        return "structure", DIRECT
    if any(k in f for k in ("jargonremoval", "jargon")):
        return "jargon", INVERSE
    if any(k in f for k in ("calibrat", "uncertaint", "confidence")):
        return "hedge", INVERSE            # excessive hedging = poor calibration proxy
    return "specificity", DIRECT           # neutral-but-informative default


def extract_features(text: str, feature_names: list[str]) -> dict[str, float]:
    """Produce a 0–100 value for each requested feature name from the text (deterministic)."""
    props = properties(text)
    out: dict[str, float] = {}
    for name in feature_names:
        prop, pol = _classify(name)
        v = props.get(prop, 50.0)
        out[name] = round(100.0 - v if pol == INVERSE else v, 3)
    return out


__all__ = ["DIRECT", "INVERSE", "properties", "extract_features"]
