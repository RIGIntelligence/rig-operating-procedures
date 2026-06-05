"""eval_harness_emitter.py — the AI eval harness (the A2 analog of the k6 load test).

Zone Z0 (control) → Z1 templates. §03.2.1 / §03.2.5 / A2-G11: emits the eval harness that
scores the AI product's outputs against golden datasets + property contracts, with a
DETERMINISTIC eval runner whose thresholds FAIL THE BUILD when breached. It emits, per
capability:

  - evals/__init__.py                 — the evals package marker
  - evals/datasets/{cap}.jsonl        — golden eval set (deterministic fixtures)
  - evals/rubrics/{cap}.yaml          — pass thresholds per capability (set at spec time)
  - evals/properties.py               — property contracts over AI outputs (no fabrication,
                                       fail-closed honored, bounded length, no PII leak)
  - evals/run_evals.py                — the DETERMINISTIC scored runner (thresholds fail it)

THE EVAL RUNNER IS DETERMINISTIC: it does NOT call a live model. It scores the eval set
against the deterministic property contracts + the fail-closed fallback behavior, so the
same datasets + rubrics always yield the same verdict — the eval gate is replayable, and
"no accuracy figure is invented" (the rubric thresholds are spec-time data, not asserted).

CRITICAL (D4): this emitter is Z0 and imports NO AI client. The eval runner it emits is
also AI-free — it scores DETERMINISTICALLY, never by calling a judge model. The no-AI lint
scans this module and MUST stay clean.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT eval harness).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file
from .ai_service_emitter import _capabilities, _fail_closed_fallback

_EVALS = "evals"


def emit(spec, target_dir: Path) -> list[str]:
    """Render the deterministic eval harness for the AI product.

    Returns sorted relative paths written. Deterministic + offline.
    """
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    caps = _capabilities(spec)
    fallback = _fail_closed_fallback(spec)

    # The evals package marker (lists the capabilities under eval).
    w(f"{_EVALS}/__init__.py", render(env, "evals/evals_init.py.j2", {"capabilities": caps}))

    # The property contracts over AI outputs (deterministic, AI-free).
    w(f"{_EVALS}/properties.py", render(env, "evals/properties.py.j2", {"fail_closed_fallback": fallback}))

    # The deterministic scored runner (thresholds fail the build).
    w(f"{_EVALS}/run_evals.py", render(env, "evals/run_evals.py.j2", {"capabilities": caps}))

    # Per-capability golden datasets + rubrics. The dataset's degraded (ok=False) rows MUST
    # carry the SAME fail_closed_fallback the property contract checks against, so the
    # non-fabrication property is satisfiable for a spec with a custom fallback.
    for cap in caps:
        w(
            f"{_EVALS}/datasets/{cap}.jsonl",
            render(env, "evals/dataset.jsonl.j2", {"capability": cap, "fail_closed_fallback": fallback}),
        )
        w(f"{_EVALS}/rubrics/{cap}.yaml", render(env, "evals/rubric.yaml.j2", {"capability": cap}))

    return sorted(files)


__all__ = ["emit"]
