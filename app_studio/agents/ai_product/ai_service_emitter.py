"""ai_service_emitter.py — the sandboxed Z3 runtime-AI service (the A2 product spine).

Zone Z0 (control) → Z1 templates. §03.2.1 / §03.2.4 / D4: emits the runtime AI layer onto
the A1 backend — the layer whose *scaffolding is fully deterministic* and whose only
probabilistic surface is the model call itself, which is FAIL-CLOSED. It emits:

  - server/app/ai/__init__.py        — the AI layer package marker
  - server/app/ai/provider.py        — provider-AGNOSTIC model-client adapter (pluggable;
                                       NOT hardcoded to one vendor); FAIL-CLOSED with no key
  - server/app/ai/cache.py           — content-addressed completion cache
                                       (key = sha256(prompt+model+params)) → stable replay
  - server/app/ai/ratelimit.py       — deterministic token-bucket rate limiter (fail-closed)
  - server/app/ai/circuit.py         — circuit breaker → fail-CLOSED default
  - server/app/ai/guardrails.py      — input/output validation (PII + injection filters)
  - server/app/ai/retriever.py       — RAG retrieval wiring (the rerank is slot A2-S2)
  - server/app/ai/service.py         — the orchestrator: guardrails → ratelimit → cache →
                                       circuit → provider → guardrails → cache-write
  - server/app/ai/prompts/{cap}.prompt.md — versioned prompt templates (Z1, byte-stable)
  - server/app/routers/ai.py         — /ai/{capability} endpoints (det wiring, sandboxed)
  - server/app/services/ai_service.py — the thin generation-time slot A2-S1 (orchestrate;
                                       NO model call in the slot itself)
  - server/.env.ai.example           — KEYS-ONLY (no secret values; secrets by reference)

THE BOUNDARY (D4): the AI CLIENT CODE lives ONLY in the emitted templates (the product's
Z1 output). This emitter is Z0 and imports NO AI client — it only renders templates. The
no-AI lint (regression_011) scans this module and MUST stay clean.

FAIL-CLOSED (the A2 invariant): with no provider API key the generated service boots and
serves a typed, safe fallback (degraded) — it NEVER crashes, NEVER leaks, NEVER fabricates.

CACHE-FRONTED: identical (prompt, model, params) replays from the deterministic cache, so
"rollback = replay cache". The cache is keyed by sha256 and is the determinism-of-record.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT runtime-AI service).
"""
from __future__ import annotations

import re
from pathlib import Path

from ._render import get_env, render, write_file

_SERVER = "server"
_AI = f"{_SERVER}/app/ai"

_STACK_VERSIONS = Path(__file__).resolve().parents[2] / "stack_versions.yaml"
_EXACT_VERSION_RE = re.compile(r"^\d+(?:\.\d+){0,3}$")


# ─── Capability derivation (deterministic — from the spec's RuntimeAISpec / text) ──

# The closed capability set the AI product can expose. The runtime model call sits behind
# every one of these, fail-closed. Declared, no AI — a kind not detected falls back to chat.
_KNOWN_CAPABILITIES: tuple[str, ...] = ("chat", "rag", "agent", "assistant", "intelligence")


def _capabilities(spec) -> list[str]:
    """The sorted, de-duplicated capabilities this AI product exposes.

    Derived deterministically from the spec's RuntimeAISpec.feature (the primary
    capability) plus any capability words present in the description. Always non-empty
    (defaults to ``chat``) so the AI surface is always valid. Pure: same spec → same list.
    """
    caps: list[str] = []
    rt = getattr(spec, "runtime_ai", None)
    if rt is not None and getattr(rt, "feature", ""):
        feature = str(rt.feature).strip().lower()
        if feature in _KNOWN_CAPABILITIES:
            caps.append(feature)
    text = (getattr(spec, "description", "") or "").lower()
    for cap in _KNOWN_CAPABILITIES:
        if cap in text:
            caps.append(cap)
    # RAG implies chat (the chat surface consumes retrieval); keep it simple + always-chat.
    if not caps:
        caps = ["chat"]
    if "rag" in caps and "chat" not in caps:
        caps.append("chat")
    return sorted(set(caps))


def _provider_secret_ref(spec) -> str:
    """The env var NAME (reference) for the runtime model credential — never a value.

    Prefers an explicit RuntimeAISpec.provider_secret_ref; else the deterministic default
    ``AI_PROVIDER_API_KEY``. A ``vault://x`` reference is normalized to an env var name.
    """
    rt = getattr(spec, "runtime_ai", None)
    ref = (getattr(rt, "provider_secret_ref", "") or "").strip() if rt is not None else ""
    if not ref:
        return "AI_PROVIDER_API_KEY"
    # vault://openai  → AI_PROVIDER_API_KEY (the env name the artifact reads by reference).
    if "://" in ref:
        return "AI_PROVIDER_API_KEY"
    return ref


def _model_id(spec) -> str:
    """The runtime model PIN (deterministic). Empty by default — fail-closed is the point:
    with no model + no key the service degrades, never crashes."""
    rt = getattr(spec, "runtime_ai", None)
    mid = (getattr(rt, "model_id", "") or "").strip() if rt is not None else ""
    return mid


def _fail_closed_fallback(spec) -> str:
    """The deterministic behavior when the model is unavailable/over-budget (REQUIRED for a
    real A2). Defaults to a safe typed message so the service ALWAYS has a fallback."""
    rt = getattr(spec, "runtime_ai", None)
    fb = (getattr(rt, "fail_closed_fallback", "") or "").strip() if rt is not None else ""
    return fb or "AI is temporarily unavailable. Please try again later."


def _parse_block(text: str, block: str) -> dict[str, str]:
    """Extract `key: "value"` pairs from a single top-level YAML block (no PyYAML)."""
    pins: dict[str, str] = {}
    in_block = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if not raw.startswith(" "):
            in_block = stripped.startswith(f"{block}:")
            continue
        if not in_block:
            continue
        m = re.match(r'^\s{2}([A-Za-z_]+):\s*"?([^"#]+?)"?\s*(?:#.*)?$', raw)
        if m:
            pins[m.group(1)] = m.group(2).strip()
    return pins


def _load_ai_runtime_pins() -> dict[str, str]:
    """Load + validate the exact AI-service runtime pins (httpx + tenacity-free, stdlib
    transport). Raises on a missing/loose pin so the generated pyproject can never carry an
    unpinned AI-service dependency."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    runtime = _parse_block(text, "ai_runtime")
    pins = {
        "httpx_version": runtime.get("httpx", ""),
        "pgvector_version": runtime.get("pgvector", ""),
    }
    for key, val in pins.items():
        if not val:
            raise ValueError(f"stack_versions.yaml missing an AI-runtime pin for {key}")
        if not _EXACT_VERSION_RE.match(val):
            raise ValueError(f"AI-runtime pin '{key}' is not an exact version: {val!r}")
    return pins


def emit(spec, target_dir: Path) -> list[str]:
    """Render the sandboxed runtime-AI service onto the A1 backend.

    Returns sorted relative paths written. Deterministic + offline + secret-free.
    Every emitted module is Z1 output: the AI client code is in the templates, not here.
    """
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    caps = _capabilities(spec)
    secret_env = _provider_secret_ref(spec)
    model_id = _model_id(spec)
    fallback = _fail_closed_fallback(spec)
    pins = _load_ai_runtime_pins()

    cap_ctx = {"capabilities": caps}
    svc_ctx = {
        "capabilities": caps,
        "secret_env": secret_env,
        "model_id": model_id,
        "fail_closed_fallback": fallback,
        **pins,
    }

    # The AI layer package marker.
    w(f"{_AI}/__init__.py", render(env, "ai/ai_init.py.j2", cap_ctx))

    # The provider-AGNOSTIC model-client adapter (fail-closed with no key). This is the
    # ONLY file that contains runtime AI-client code — and it is Z1 OUTPUT, not Z0.
    w(f"{_AI}/provider.py", render(env, "ai/provider.py.j2", svc_ctx))

    # The deterministic content-addressed completion cache (stable replay).
    w(f"{_AI}/cache.py", render(env, "ai/cache.py.j2", {}))

    # The deterministic token-bucket rate limiter (fail-closed over budget).
    w(f"{_AI}/ratelimit.py", render(env, "ai/ratelimit.py.j2", {}))

    # The circuit breaker → fail-CLOSED default.
    w(f"{_AI}/circuit.py", render(env, "ai/circuit.py.j2", {}))

    # Input/output guardrails (PII + prompt-injection filters; deterministic checks).
    w(f"{_AI}/guardrails.py", render(env, "ai/guardrails.py.j2", {}))

    # RAG retrieval wiring (rerank is the slot A2-S2; the wiring is deterministic).
    w(f"{_AI}/retriever.py", render(env, "ai/retriever.py.j2", {}))

    # The orchestrator: guardrails → ratelimit → cache → circuit → provider → guardrails.
    w(f"{_AI}/service.py", render(env, "ai/service.py.j2", svc_ctx))

    # Versioned prompt templates (Z1 — RIG-owned, byte-stable, NOT slot-authored).
    for cap in caps:
        w(f"{_AI}/prompts/{cap}.prompt.md", render(env, "ai/capability.prompt.md.j2", {"capability": cap}))

    # The /ai/{capability} endpoints (deterministic wiring, sandboxed handler).
    w(f"{_SERVER}/app/routers/ai.py", render(env, "ai/ai_router.py.j2", svc_ctx))

    # The thin generation-time slot A2-S1 (orchestrate; NO model call in the slot itself).
    # Emit a services package marker so app.services.ai_service imports as a package member
    # (the A1 backend leaves services/ a bare dir; A2 makes it a proper package). Idempotent.
    services_init = target_dir / _SERVER / "app" / "services" / "__init__.py"
    if not services_init.exists():
        w(f"{_SERVER}/app/services/__init__.py", render(env, "ai/services_init.py.j2", {}))
    w(f"{_SERVER}/app/services/ai_service.py", render(env, "ai/orchestrate_slot.py.j2", cap_ctx))

    # Keys-only AI provider env (secrets by reference; no secret values).
    w(f"{_SERVER}/.env.ai.example", render(env, "ai/ai.env.example.j2", {"secret_env": secret_env}))

    # Deterministically wire the AI router into the A1 main.py app factory so the
    # /ai/{capability} seam is actually SERVED (not just present on disk).
    _wire_ai_router(target_dir)
    files.append(f"{_SERVER}/app/main.py")

    return sorted(files)


_IMPORT_LINE = "from .routers.ai import router as ai_router\n"
_INCLUDE_LINE = "    app.include_router(ai_router)\n"


def _wire_ai_router(target_dir: Path) -> None:
    """Insert the AI-router import + include into the generated A1 main.py.

    Idempotent (re-running adds nothing twice) and deterministic: the import is placed
    directly after the ``from .config import settings`` line and the include is inserted
    immediately before the factory's ``return app``. Mirrors the proven A3 router-wiring so
    the A1 backend-only and FE-only paths are never touched (their byte-shape is unchanged).
    """
    main_path = target_dir / _SERVER / "app" / "main.py"
    src = main_path.read_text(encoding="utf-8")
    if "ai_router" in src:
        return  # already wired (idempotent)

    lines = src.splitlines(keepends=True)

    # 1) import: directly after `from .config import settings` (keeps the block grouped).
    out: list[str] = []
    inserted_import = False
    for line in lines:
        out.append(line)
        if not inserted_import and line.startswith("from .config import settings"):
            out.append(_IMPORT_LINE)
            inserted_import = True
    if not inserted_import:
        out = [_IMPORT_LINE] + out

    # 2) include: before the factory's `return app` (the only such line).
    final: list[str] = []
    inserted_include = False
    for line in out:
        if not inserted_include and line.strip() == "return app":
            final.append(_INCLUDE_LINE)
            inserted_include = True
        final.append(line)

    main_path.write_text("".join(final), encoding="utf-8")


__all__ = ["emit"]
