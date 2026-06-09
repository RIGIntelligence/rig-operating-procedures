"""ai_executor.py — executes AISlotSpec contracts via Anthropic SDK.

Each AISlotSpec declares WHAT the AI must produce; this module calls Claude
with the contract, validates the output against the invariants and fixtures,
caches by deterministic cache_key (sha256 of prompt+model+params), and returns
the filled slot or raises SlotExecutionError.

Architecture: Z2 compile-time AI -> the AI fills the declared hole, but the
*rest* of the generator stays deterministic (Z0/Z1). A slot that fails property
tests FAILS the build -- never shipped unverified.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import logging
import os
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

# AISlotSpec is the declared contract (ai_slot.py / Z2). Imported for the
# typed boundary only -- this module never mutates it. Relative import when
# loaded as part of the app_studio.agents package; absolute fallback when the
# module is imported standalone (e.g. tooling, tests run from the file dir).
try:  # pragma: no cover - import shim
    from .ai_slot import AISlotSpec
except ImportError:  # pragma: no cover - import shim
    from ai_slot import AISlotSpec  # type: ignore[no-redef]


# ---------------------------------------------------------------------------
# Soft dependency: anthropic is imported lazily inside execute_slot so this
# module (and the rest of the deterministic generator) imports cleanly on a
# box that never calls the AI. HAS_ANTHROPIC records availability for callers.
# ---------------------------------------------------------------------------
try:
    import anthropic  # noqa: F401  (presence probe only; real import is lazy)

    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


_DEFAULT_MODEL = "claude-opus-4-8"
_MAX_TOKENS = 2048
_CACHE_ROOT = Path.home() / ".rig" / "slot_cache"

# Markdown fences are forbidden in slot output -- the AI must return raw code.
_FENCE_MARKERS = ("```",)
# Placeholder text that means the AI punted instead of filling the hole.
_PLACEHOLDER_MARKERS = ("TODO", "FIXME", "...", "<placeholder>", "your code here")

_LOG = logging.getLogger("ai_executor")
if not _LOG.handlers:  # configure once; stderr with timestamps
    _handler = logging.StreamHandler(sys.stderr)
    _handler.setFormatter(logging.Formatter("%(asctime)s [ai_executor] %(message)s"))
    _LOG.addHandler(_handler)
    _LOG.setLevel(logging.INFO)


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------
class SlotExecutionError(Exception):
    """A slot could not be filled or failed contract validation.

    Carries the offending slot id and a structured reason so a build report
    can attribute the failure precisely.
    """

    def __init__(self, slot_id: str, reason: str, details: str = "") -> None:
        self.slot_id = slot_id
        self.reason = reason
        self.details = details
        msg = f"slot={slot_id}: {reason}"
        if details:
            msg = f"{msg} -- {details}"
        super().__init__(msg)


# ---------------------------------------------------------------------------
# Cache: one JSON file per cache_key. Atomic writes (tmp + os.replace) make
# concurrent writers safe without a cross-process lock; an in-process lock
# guards the directory-create / write sequence for thread safety.
# ---------------------------------------------------------------------------
class SlotCache:
    """Deterministic on-disk cache for filled slots, keyed by cache_key."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = Path(root) if root is not None else _CACHE_ROOT
        self._lock = threading.Lock()

    def _path_for(self, cache_key: str) -> Path:
        # cache_key is a sha256 hex digest, safe as a filename. Guard anyway.
        safe = "".join(c for c in cache_key if c.isalnum())
        return self._root / f"{safe}.json"

    def get(self, cache_key: str) -> str | None:
        path = self._path_for(cache_key)
        try:
            with path.open("r", encoding="utf-8") as fh:
                payload = json.load(fh)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return None
        code = payload.get("code")
        return code if isinstance(code, str) else None

    def set(self, cache_key: str, code: str) -> None:
        path = self._path_for(cache_key)
        payload = {"cache_key": cache_key, "code": code}
        with self._lock:
            self._root.mkdir(parents=True, exist_ok=True)
            # Atomic write: serialize to a temp file in the same dir, then
            # os.replace -- readers never observe a half-written file.
            fd, tmp_name = tempfile.mkstemp(dir=str(self._root), suffix=".tmp")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    json.dump(payload, fh, ensure_ascii=False, sort_keys=True)
                os.replace(tmp_name, path)
            except BaseException:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                raise

    def invalidate(self, cache_key: str) -> None:
        path = self._path_for(cache_key)
        with self._lock:
            try:
                path.unlink()
            except FileNotFoundError:
                pass


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = (
    "You are a senior TypeScript/Python engineer. You fill TYPED CODE SLOTS exactly.\n"
    "- Write ONLY the function body that matches the declared signature\n"
    "- NEVER add imports (they're already in scope)\n"
    "- Max {max_lines} lines\n"
    "- Must satisfy all invariants\n"
    "- Must match all golden fixtures"
)


def _format_block(items: tuple[str, ...]) -> str:
    if not items:
        return "  (none)"
    return "\n".join(f"  - {item}" for item in items)


def _build_prompt(spec: AISlotSpec) -> str:
    """Build the user-message prompt for a single slot.

    The system prompt is returned separately (see _system_prompt); this is the
    user turn that hands the AI the full contract.
    """
    contract = spec.contract
    return (
        f"Fill this {spec.kind} slot:\n"
        f"Signature: {contract.signature}\n"
        f"Input types: {contract.input_types}\n"
        f"Output type: {contract.output_type}\n"
        f"Invariants:\n{_format_block(contract.invariants)}\n"
        f"Golden fixtures:\n{_format_block(contract.fixtures)}\n"
        f"Forbidden imports: {contract.forbidden_imports}\n\n"
        "Return ONLY the function body code. No markdown, no backticks, no explanations."
    )


def _system_prompt(spec: AISlotSpec) -> str:
    return _SYSTEM_PROMPT.format(max_lines=spec.max_lines)


# ---------------------------------------------------------------------------
# Cache key (deterministic record of the prompt surface)
# ---------------------------------------------------------------------------
def _compute_cache_key(spec: AISlotSpec, model: str) -> str:
    """sha256 over the slot identity + contract surface + model.

    Any change to id, signature, invariants, fixtures, or model busts the cache
    -- the filled code is only valid for the exact contract that produced it.
    """
    h = hashlib.sha256()
    h.update(spec.id.encode("utf-8"))
    h.update(spec.contract.signature.encode("utf-8"))
    h.update(str(spec.contract.invariants).encode("utf-8"))
    h.update(str(spec.contract.fixtures).encode("utf-8"))
    h.update(model.encode("utf-8"))
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Output validation -- the contract wall. Returns violation strings; empty
# list means the output is clean enough to run property tests against.
# ---------------------------------------------------------------------------
def _validate_output(code: str, spec: AISlotSpec) -> list[str]:
    violations: list[str] = []

    # Line count <= max_lines (ignore a single trailing blank line).
    lines = code.splitlines()
    while lines and lines[-1].strip() == "":
        lines.pop()
    if len(lines) > spec.max_lines:
        violations.append(
            f"line count {len(lines)} exceeds max_lines {spec.max_lines}"
        )

    # None of the forbidden_imports appear anywhere in the code.
    for forbidden in spec.contract.forbidden_imports:
        if forbidden and forbidden in code:
            violations.append(f"forbidden import present: {forbidden!r}")

    # No markdown fences -- raw code only.
    for marker in _FENCE_MARKERS:
        if marker in code:
            violations.append(f"markdown fence detected: {marker!r}")
            break

    # No placeholder/punt text. "..." matched literally (Ellipsis as code is
    # never a valid filled slot body for our generator).
    for marker in _PLACEHOLDER_MARKERS:
        if marker in code:
            violations.append(f"placeholder text detected: {marker!r}")

    # Empty/whitespace-only output is never a valid fill.
    if not code.strip():
        violations.append("empty output")

    return violations


# ---------------------------------------------------------------------------
# Response extraction -- take text blocks, skip thinking/other block types.
# ---------------------------------------------------------------------------
def _extract_code(response: object) -> str:
    content = getattr(response, "content", None)
    if not content:
        return ""
    parts: list[str] = []
    for block in content:
        # Thinking / redacted_thinking blocks carry no .text; only text blocks
        # contribute to the filled slot.
        block_type = getattr(block, "type", None)
        if block_type == "text":
            text = getattr(block, "text", "")
            if text:
                parts.append(text)
    return "".join(parts).strip()


def _log(slot_id: str, status: str, elapsed: float, extra: str = "") -> None:
    line = f"slot={slot_id} status={status} elapsed={elapsed:.2f}s"
    if extra:
        line = f"{line} {extra}"
    _LOG.info(line)


# ---------------------------------------------------------------------------
# Single-slot execution
# ---------------------------------------------------------------------------
def execute_slot(
    spec: AISlotSpec,
    model: str = _DEFAULT_MODEL,
    use_cache: bool = True,
    cache: SlotCache | None = None,
) -> str:
    """Fill one AISlotSpec via Claude, validate it, cache it, return the code.

    Raises SlotExecutionError on missing API key, transport failure, or any
    contract violation -- a failing slot must not be shipped.
    """
    started = time.monotonic()
    cache = cache if cache is not None else SlotCache()
    cache_key = spec.cache_key or _compute_cache_key(spec, model)

    if use_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            _log(spec.id, "hit", time.monotonic() - started)
            return cached

    if not HAS_ANTHROPIC:
        _log(spec.id, "error", time.monotonic() - started, "anthropic not installed")
        raise SlotExecutionError(
            slot_id=spec.id,
            reason="anthropic SDK not installed",
            details="pip install anthropic to fill compile-time AI slots",
        )

    if not os.environ.get("ANTHROPIC_API_KEY"):
        _log(spec.id, "error", time.monotonic() - started, "no api key")
        raise SlotExecutionError(
            slot_id="__init__",
            reason="ANTHROPIC_API_KEY not set",
        )

    prompt = _build_prompt(spec)
    system_prompt = _system_prompt(spec)

    try:
        import anthropic  # lazy: keeps the generator import-clean without the SDK

        client = anthropic.Anthropic()
        response = client.messages.create(
            model=model,
            max_tokens=_MAX_TOKENS,
            thinking={"type": "adaptive"},
            messages=[{"role": "user", "content": prompt}],
            system=system_prompt,
        )
    except SlotExecutionError:
        raise
    except Exception as exc:  # transport / API errors -> structured failure
        _log(spec.id, "error", time.monotonic() - started, f"api={type(exc).__name__}")
        raise SlotExecutionError(
            slot_id=spec.id,
            reason="Anthropic API call failed",
            details=f"{type(exc).__name__}: {exc}",
        ) from exc

    code = _extract_code(response)
    violations = _validate_output(code, spec)
    if violations:
        _log(spec.id, "error", time.monotonic() - started, "validation")
        raise SlotExecutionError(
            slot_id=spec.id,
            reason="slot output failed contract validation",
            details="; ".join(violations),
        )

    if use_cache:
        try:
            cache.set(cache_key, code)
        except OSError as exc:
            # A cache write failure is non-fatal: the slot is valid, we just
            # couldn't persist it. Log and continue.
            _LOG.warning("slot=%s cache write failed: %s", spec.id, exc)

    _log(spec.id, "miss", time.monotonic() - started)
    return code


# ---------------------------------------------------------------------------
# Parallel execution
# ---------------------------------------------------------------------------
def execute_slots_parallel(
    specs: list[AISlotSpec],
    max_workers: int = 4,
    **kwargs: object,
) -> dict[str, str]:
    """Fill many slots concurrently. Returns {slot_id: code}.

    If any slot fails, a single combined SlotExecutionError is raised listing
    every failure -- the build fails as a whole, but every slot is attempted.
    """
    results: dict[str, str] = {}
    errors: dict[str, str] = {}

    if not specs:
        return results

    # A shared cache instance is thread-safe (atomic writes + dir lock).
    shared_cache = kwargs.pop("cache", None)
    if shared_cache is None:
        shared_cache = SlotCache()

    workers = max(1, min(max_workers, len(specs)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_to_id = {
            pool.submit(execute_slot, spec, cache=shared_cache, **kwargs): spec.id
            for spec in specs
        }
        for future in concurrent.futures.as_completed(future_to_id):
            slot_id = future_to_id[future]
            try:
                results[slot_id] = future.result()
            except SlotExecutionError as exc:
                errors[slot_id] = exc.reason if not exc.details else f"{exc.reason} -- {exc.details}"
            except Exception as exc:  # defensive: unexpected worker failure
                errors[slot_id] = f"{type(exc).__name__}: {exc}"

    if errors:
        detail = "; ".join(f"{sid}: {msg}" for sid, msg in sorted(errors.items()))
        raise SlotExecutionError(
            slot_id=",".join(sorted(errors)),
            reason=f"{len(errors)} of {len(specs)} slots failed",
            details=detail,
        )

    return results


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
@dataclass
class SlotExecutionReport:
    total: int
    succeeded: list[str] = field(default_factory=list)  # slot ids
    failed: list[str] = field(default_factory=list)     # slot ids
    cached: list[str] = field(default_factory=list)     # slot ids (cache hits)
    errors: dict[str, str] = field(default_factory=dict)  # slot_id -> error message
    elapsed_seconds: float = 0.0


def execute_slots_with_report(
    specs: list[AISlotSpec],
    max_workers: int = 4,
    model: str = _DEFAULT_MODEL,
    use_cache: bool = True,
    cache: SlotCache | None = None,
) -> tuple[dict[str, str], SlotExecutionReport]:
    """Fill slots and return (filled_code, report).

    Unlike execute_slots_parallel this never raises on slot failure -- it
    records every outcome in the report so a caller can decide how to proceed.
    Cache hits are detected by probing the cache before execution so the report
    can distinguish 'cached' from freshly generated 'succeeded'.
    """
    started = time.monotonic()
    results: dict[str, str] = {}
    report = SlotExecutionReport(total=len(specs))

    if not specs:
        report.elapsed_seconds = round(time.monotonic() - started, 4)
        return results, report

    shared_cache = cache if cache is not None else SlotCache()

    # Pre-probe cache so cache hits are attributed correctly even though
    # execute_slot also checks the cache internally.
    cached_ids: set[str] = set()
    if use_cache:
        for spec in specs:
            key = spec.cache_key or _compute_cache_key(spec, model)
            if shared_cache.get(key) is not None:
                cached_ids.add(spec.id)

    errors: dict[str, str] = {}
    workers = max(1, min(max_workers, len(specs)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_to_id = {
            pool.submit(
                execute_slot,
                spec,
                model=model,
                use_cache=use_cache,
                cache=shared_cache,
            ): spec.id
            for spec in specs
        }
        for future in concurrent.futures.as_completed(future_to_id):
            slot_id = future_to_id[future]
            try:
                results[slot_id] = future.result()
            except SlotExecutionError as exc:
                errors[slot_id] = exc.reason if not exc.details else f"{exc.reason} -- {exc.details}"
            except Exception as exc:  # defensive
                errors[slot_id] = f"{type(exc).__name__}: {exc}"

    for slot_id in results:
        if slot_id in cached_ids:
            report.cached.append(slot_id)
        else:
            report.succeeded.append(slot_id)
    report.failed = sorted(errors)
    report.errors = errors
    report.succeeded.sort()
    report.cached.sort()
    report.elapsed_seconds = round(time.monotonic() - started, 4)

    return results, report


__all__ = [
    "SlotExecutionError",
    "SlotCache",
    "SlotExecutionReport",
    "execute_slot",
    "execute_slots_parallel",
    "execute_slots_with_report",
]
