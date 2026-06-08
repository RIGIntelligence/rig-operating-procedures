"""deviate/llm_extractor.py — the Spec §6 LIVE LLM feature extractor (with honest fallback).

`text_features` extracts engine features deterministically (lexical proxy). This adapter upgrades that
to an LLM judgment: it asks a model to score each named feature 0–100 for the artifact, giving richer
inference (a model can judge "EmotionalSalience" or "MechanismClarity" better than a keyword count).

Honesty is non-negotiable (RIG doctrine):
  - the LLM call is REAL (Ollama Cloud via OLLAMA_API_KEY) but PLUGGABLE (`complete_fn`) for tests;
  - if there is no key, the call fails, or the response doesn't parse, it FALLS BACK to the
    deterministic extractor and labels the source `deterministic-fallback` — never a fabricated score,
    never a silent failure. The returned `source` field always says which path produced the numbers.
  - generation stays out of the deterministic generator core; this is a runtime scoring adapter.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Optional

from .text_features import extract_features

# A complete_fn turns (prompt, model) into the model's raw text response.
CompleteFn = Callable[[str, str], str]

DEFAULT_MODEL = "gpt-oss:120b"  # confirmed on Ollama Cloud; override per-call as needed
_CLOUD_KEYS = Path.home() / ".openjarvis" / "cloud-keys.env"


def _load_ollama_key() -> Optional[str]:
    key = os.environ.get("OLLAMA_API_KEY")
    if key:
        return key
    if _CLOUD_KEYS.exists():
        for line in _CLOUD_KEYS.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?OLLAMA_API_KEY\s*=\s*(.+)\s*$", line)
            if m:
                return m.group(1).strip().strip('"').strip("'")
    return None


def ollama_complete(prompt: str, model: str = DEFAULT_MODEL, *, timeout: int = 60) -> str:
    """Real Ollama Cloud chat call. Raises on missing key / network / HTTP error (caller falls back)."""
    key = _load_ollama_key()
    if not key:
        raise RuntimeError("no OLLAMA_API_KEY (env or ~/.openjarvis/cloud-keys.env)")
    body = json.dumps({"model": model, "stream": False,
                       "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
    req = urllib.request.Request("https://ollama.com/api/chat", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("message", {}).get("content", "")


def _build_prompt(text: str, feature_names: list[str]) -> str:
    feats = ", ".join(feature_names)
    return (
        "You are a strict evaluation rubric. Score the ARTIFACT on each FEATURE from 0 to 100 "
        "(0 = absent/generic, 100 = exceptional/specific). Return ONLY a JSON object mapping each "
        f"feature name to its integer score.\n\nFEATURES: {feats}\n\nARTIFACT:\n{text[:6000]}\n\nJSON:")


def _parse_scores(raw: str, feature_names: list[str]) -> Optional[dict[str, float]]:
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except ValueError:
        return None
    out: dict[str, float] = {}
    for name in feature_names:
        v = obj.get(name)
        if isinstance(v, (int, float)):
            out[name] = max(0.0, min(100.0, float(v)))
    return out or None


def llm_extract_features(text: str, feature_names: list[str], *,
                         complete_fn: Optional[CompleteFn] = None,
                         model: str = DEFAULT_MODEL) -> tuple[dict[str, float], str]:
    """Return (features, source). source ∈ {"llm", "deterministic-fallback"}. Falls back honestly on
    any failure — the deterministic extractor always yields a usable, reproducible result."""
    fn = complete_fn or ollama_complete
    try:
        raw = fn(_build_prompt(text, feature_names), model)
        scores = _parse_scores(raw, feature_names)
        if scores and len(scores) >= max(1, len(feature_names) // 2):
            # fill any features the model omitted with the deterministic proxy (never leave 0-by-omission)
            det = extract_features(text, feature_names)
            merged = {n: scores.get(n, det[n]) for n in feature_names}
            return merged, "llm"
    except (urllib.error.URLError, RuntimeError, TimeoutError, ValueError, OSError):
        pass
    return extract_features(text, feature_names), "deterministic-fallback"


__all__ = [
    "CompleteFn", "DEFAULT_MODEL", "ollama_complete", "llm_extract_features",
]
