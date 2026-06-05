"""ai_product — the A2_AI_PRODUCT composition (P4c, D7 canonical A2).

A2 is NOT a separate stack (§03.2): it is the PROVEN A1 backend + a RUNTIME AI service layer
+ an eval harness + a chat/RAG surface + the orthogonal owner flag (D7 Axis 2). The runtime
AI IS the product — it is sandboxed, cache-fronted, rate-limited, and FAIL-CLOSED (D4 / Z3),
and it NEVER enters the generator/control/verification path. One pipeline, one more pack.

``compose(spec, target_dir, owner)`` runs the A2-specific tiers ON TOP of an already-emitted
A1 backend (studio.py emits ``server/`` first via the backend pipeline, then calls this):

    ai_service_emitter.emit(spec, dir)    → server/app/ai/* (provider/cache/ratelimit/circuit/
                                           guardrails/retriever/service + versioned prompts) +
                                           server/app/routers/ai.py (the /ai/{cap} seam) +
                                           the thin A2-S1 orchestrate slot + keys-only env
    eval_harness_emitter.emit(spec, dir)   → evals/* (golden datasets + property contracts +
                                           rubrics + a DETERMINISTIC eval runner)
    ai_surface_emitter.emit(spec, dir)     → ai_surface/* (chat/RAG UI consuming the typed seam)
    owner_overlay.apply(spec, dir, owner)  → owner=client: white-label chat theme + tenant mw

THE CRITICAL BOUNDARY (D4): every module in THIS package is Zone Z0 (generator control) and
imports ZERO AI client. The runtime AI-client code lives ONLY inside the emitted Jinja
TEMPLATES (the product's Z1 output) — fine, because templates are output, not the generator.
The no-AI lint (regression_011) scans this package and MUST stay clean.

Every tier is DETERMINISTIC + OFFLINE + secret-free. Provider credentials are read BY
REFERENCE (fail-closed) — no model key ever appears in the artifact. With no key the
generated AI service degrades to a safe typed fallback; it never crashes or leaks.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT).
"""
from __future__ import annotations

from pathlib import Path

from . import (
    ai_service_emitter,
    eval_harness_emitter,
    ai_surface_emitter,
    owner_overlay,
)


def compose(spec, target_dir: Path, owner: str = "RIG-internal") -> list[str]:
    """Run the A2 AI-product composition over an already-emitted A1 backend.

    Precondition: the A1 backend has emitted ``server/openapi.json`` (studio.py runs the
    backend pipeline before this). Returns the sorted list of A2-specific relative paths
    written (the runtime AI service, the eval harness, the chat/RAG surface, owner overlay).

    Deterministic: same spec + owner → byte-identical A2 subtree.
    """
    target_dir = Path(target_dir)
    files: list[str] = []

    # 1) The sandboxed runtime-AI service (cache-fronted, rate-limited, fail-closed) + seam.
    files.extend(ai_service_emitter.emit(spec, target_dir))
    # 2) The eval harness: golden evals + property contracts + a deterministic eval runner.
    files.extend(eval_harness_emitter.emit(spec, target_dir))
    # 3) The chat/RAG product UI consuming the typed seam.
    files.extend(ai_surface_emitter.emit(spec, target_dir))
    # 4) The owner flag: owner=client adds white-label chat theme + tenant scoping; else nothing.
    files.extend(owner_overlay.apply(spec, target_dir, owner))

    return sorted(set(files))


__all__ = ["compose"]
