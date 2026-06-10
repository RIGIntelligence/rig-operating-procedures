"""spec_lift.py — Intent Architect AI lift for spec comprehension (Phase 2).

Runs ONLY when ``--ai`` / ``ai_lift=True`` is set. The deterministic
``spec_parser`` output is ALWAYS the floor: the lift may ADD inferred pages
and integrations it missed, but may NEVER drop a page the baseline identified,
and falls back transparently when the model is unavailable.

Contract:
  lift_spec(spec_text, baseline) -> (lifted_AppSpec, receipt_dict)

Floor rules (hard):
  - Never drop a baseline page.
  - Per-field confidence < 0.5 -> keep baseline value for that field.
  - Model unavailable / over-cap / JSON parse failure -> return baseline unchanged.
  - Receipt is ALWAYS written (status="fallback" when model is skipped).

Caching: sha256(prompt + model_id + spec_text) stored in ~/.rig/slot_cache/.
Cost cap: default $0.10 per call (claude-sonnet-4-6 input pricing).
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .spec_parser import AppSpec

logger = logging.getLogger(__name__)

_MODEL = "claude-sonnet-4-6"
_MAX_TOKENS = 2048
_TEMPERATURE = 1.0  # required for extended thinking, but we disable thinking; use 1 as default
_CACHE_DIR = Path.home() / ".rig" / "slot_cache" / "spec_lift"
_COST_CAP_USD = 0.10

# Estimated input cost per token for claude-sonnet-4-6 at list price ($3/M input)
_INPUT_COST_PER_TOKEN = 3.0 / 1_000_000
# Max input tokens before we abort to stay under cap
_MAX_INPUT_TOKENS_ESTIMATE = int(_COST_CAP_USD / _INPUT_COST_PER_TOKEN)

_SYSTEM_PROMPT_BASE = """\
You are the Intent Architect for RIG App Studio. You convert a one-paragraph
app description into a precise, buildable AppSpec. You never invent features the user
did not imply. You output STRICT JSON matching the AppSpec schema and nothing else.
No markdown fences, no prose, no explanation — raw JSON only.
"""

_SYSTEM_PROMPT = _SYSTEM_PROMPT_BASE  # may be enriched at runtime via _build_system_prompt()


def _build_system_prompt(archetype: str | None = None, domain: str | None = None) -> str:
    """Construct system prompt, injecting Recall vault doctrine when available."""
    try:
        from ..recall import get_doctrine_snippet
        snippet = get_doctrine_snippet(archetype=archetype, domain=domain)
    except Exception:
        snippet = ""
    if not snippet:
        return _SYSTEM_PROMPT_BASE
    return (
        _SYSTEM_PROMPT_BASE
        + "\n\n## Authored Experience Doctrine\n"
        + "Apply these principles when inferring app structure and UX:\n\n"
        + snippet
        + "\n"
    )

_USER_PROMPT_TEMPLATE = """\
INPUT:
  spec_text: {spec_text}
  baseline: {baseline_json}
{rag_section}
TASK:
1. Identify the app name (concise, product-like — not the literal first words).
2. Enumerate pages a competent product designer would infer, including ones implied
   but unnamed (e.g. "a Kanban board" -> Board page + Card detail; "checkout" ->
   Cart, Checkout, Order-confirmation). For each page: {{name, title, route_path, component_name, description}}.
3. Detect integrations ONLY if implied: supabase, stripe, auth, realtime, file-upload.
4. Detect interaction patterns that change components: drag-drop, infinite-scroll,
   multi-step-form, data-table, kanban-columns, calendar.
5. Choose a theme keyword from the spec's tone (minimal | editorial | dashboard | playful).

RULES:
- Default to the baseline when unsure; never DROP a baseline page.
- Use the SIMILAR APPS section above as inspiration for page structure and field labels
  when the domain matches — do NOT copy verbatim, adapt to this specific spec.
- confidence per field in [0,1]; if < 0.5, fall back to baseline for that field.
- No prose. STRICT JSON: {{"name", "name_slug", "description", "pages": [{{"name", "title", \
"route_path", "component_name", "description"}}], "components": [], \
"integrations": [], "interaction_patterns": [], "theme", "has_auth", "has_stripe", \
"has_supabase", "confidence": {{}}}}
"""


def _fetch_rag_examples(spec_text: str, archetype: str | None, top_k: int = 3) -> list[dict]:
    """Fetch top_k diverse RAG patterns for use as in-prompt examples. Never raises."""
    try:
        from ..rag.retriever import retrieve_top_k_hints
        return retrieve_top_k_hints(spec_text, archetype=archetype, top_k=top_k)
    except Exception:
        return []


def _format_rag_section(examples: list[dict]) -> str:
    """Format RAG examples as a prompt section. Returns '' when examples is empty."""
    if not examples:
        return ""
    lines = ["SIMILAR APPS (use as structural reference):"]
    for i, ex in enumerate(examples, 1):
        domain = ex.get("domain", "unknown")
        stat_labels = ex.get("stat_labels", [])
        table_entity = ex.get("table_entity", "")
        table_columns = ex.get("table_columns", [])
        recent_title = ex.get("recent_title", "")
        form_fields = ex.get("form_fields", [])
        lines.append(f"  [{i}] domain={domain}")
        if stat_labels:
            lines.append(f"      stats: {', '.join(str(s) for s in stat_labels[:4])}")
        if table_entity:
            lines.append(f"      main entity: {table_entity}")
            if table_columns:
                lines.append(f"      columns: {', '.join(str(c) for c in table_columns[:5])}")
        if recent_title:
            lines.append(f"      recent activity label: {recent_title}")
        if form_fields:
            lines.append(f"      key form fields: {', '.join(str(f) for f in form_fields[:5])}")
    return "\n".join(lines) + "\n"


def _cache_key(spec_text: str, rag_fingerprint: str = "") -> str:
    payload = f"{_MODEL}||{spec_text}||{rag_fingerprint}"
    return hashlib.sha256(payload.encode()).hexdigest()


def _read_cache(key: str) -> dict | None:
    path = _CACHE_DIR / f"{key}.json"
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def _write_cache(key: str, data: dict) -> None:
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = _CACHE_DIR / f"{key}.tmp"
    tmp.write_text(json.dumps(data))
    tmp.rename(_CACHE_DIR / f"{key}.json")


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "app"


def _apply_lift(baseline: "AppSpec", lifted: dict, confidence: dict) -> "AppSpec":
    """Merge lifted fields onto the baseline, respecting floor rules."""
    from .spec_parser import AppSpec, PageSpec, IntegrationSpec, IntegrationKind

    # Pages: start from baseline, add any NEW pages the lift found
    baseline_routes = {p.route_path for p in baseline.pages}
    merged_pages = list(baseline.pages)

    lift_pages = lifted.get("pages", [])
    if isinstance(lift_pages, list) and confidence.get("pages", 0) >= 0.5:
        for lp in lift_pages:
            if not isinstance(lp, dict):
                continue
            route = lp.get("route_path", "")
            if route and route not in baseline_routes:
                merged_pages.append(PageSpec(
                    name=str(lp.get("name", "")),
                    title=str(lp.get("title", "")),
                    route_path=route,
                    component_name=str(lp.get("component_name", "")),
                    description=str(lp.get("description", "")),
                ))
                baseline_routes.add(route)

    # Theme
    theme = baseline.theme
    lift_theme = lifted.get("theme", "")
    if lift_theme in ("minimal", "editorial", "dashboard", "playful") and confidence.get("theme", 0) >= 0.5:
        theme = lift_theme

    # Auth / stripe / supabase
    has_auth = baseline.has_auth or (bool(lifted.get("has_auth")) and confidence.get("has_auth", 0) >= 0.5)
    has_stripe = baseline.has_stripe or (bool(lifted.get("has_stripe")) and confidence.get("has_stripe", 0) >= 0.5)
    has_supabase = baseline.has_supabase or (bool(lifted.get("has_supabase")) and confidence.get("has_supabase", 0) >= 0.5)

    # Integrations: add any new ones implied by the lift flags
    existing_kinds = {i.kind.value for i in baseline.integrations}
    new_integrations = list(baseline.integrations)
    lift_integ = lifted.get("integrations", [])
    if isinstance(lift_integ, list) and confidence.get("integrations", 0) >= 0.5:
        for kind_name in lift_integ:
            if kind_name not in existing_kinds:
                try:
                    new_integrations.append(IntegrationSpec(kind=IntegrationKind(kind_name)))
                    existing_kinds.add(kind_name)
                except ValueError:
                    pass

    # Apply has_auth / has_stripe / has_supabase to integrations list too
    for flag, kind_str in [("auth", has_auth), ("stripe", has_stripe), ("supabase", has_supabase)]:
        if kind_str and flag not in existing_kinds:
            try:
                new_integrations.append(IntegrationSpec(kind=IntegrationKind(flag)))
                existing_kinds.add(flag)
            except ValueError:
                pass

    # Return a new AppSpec with the merged fields (immutable pattern)
    from dataclasses import replace
    return replace(
        baseline,
        pages=merged_pages,
        theme=theme,
        has_auth=has_auth,
        has_stripe=has_stripe,
        has_supabase=has_supabase,
        integrations=tuple(new_integrations),
    )


def lift_spec(
    spec_text: str,
    baseline: "AppSpec",
    *,
    cost_cap_usd: float = _COST_CAP_USD,
    api_key: str | None = None,
    archetype: str | None = None,
    domain: str | None = None,
) -> tuple["AppSpec", dict]:
    """Lift the baseline AppSpec using the Intent Architect.

    Returns (lifted_spec, receipt_dict).
    On any failure (no API key, network error, parse error, over-cap),
    returns (baseline_unchanged, receipt with status="fallback").
    """
    t0 = time.time()

    # Fetch RAG pattern examples before cache key so different RAG context = different entry
    rag_examples = _fetch_rag_examples(spec_text, archetype=archetype, top_k=3)
    rag_fingerprint = hashlib.md5(
        json.dumps([ex.get("domain") for ex in rag_examples], sort_keys=True).encode()
    ).hexdigest()[:8]
    rag_section = _format_rag_section(rag_examples)

    cache_key = _cache_key(spec_text, rag_fingerprint)
    receipt_base: dict = {
        "model": _MODEL,
        "cache_key": cache_key,
        "cost_cap_usd": cost_cap_usd,
        "elapsed_ms": 0,
        "rag_examples": [ex.get("domain") for ex in rag_examples],
        "rag_fingerprint": rag_fingerprint,
    }

    # Check cache first
    cached = _read_cache(cache_key)
    if cached:
        elapsed = round((time.time() - t0) * 1000, 2)
        try:
            lifted = json.loads(cached["raw_json"])
            confidence = lifted.get("confidence", {})
            spec = _apply_lift(baseline, lifted, confidence)
            return spec, {**receipt_base, "status": "cache_hit", "elapsed_ms": elapsed}
        except Exception:
            pass  # corrupt cache entry — fall through to live call

    # Check API key availability
    resolved_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
    if not resolved_key:
        elapsed = round((time.time() - t0) * 1000, 2)
        return baseline, {**receipt_base, "status": "fallback", "reason": "no_api_key", "elapsed_ms": elapsed}

    # Lazy-import Anthropic (keeps the deterministic core AI-free)
    try:
        import anthropic as _anthropic
    except ImportError:
        elapsed = round((time.time() - t0) * 1000, 2)
        return baseline, {**receipt_base, "status": "fallback", "reason": "anthropic_not_installed", "elapsed_ms": elapsed}

    # Guard cost cap: rough estimate on prompt size
    baseline_json = json.dumps(baseline.to_dict(), separators=(",", ":"))
    prompt_chars = len(_USER_PROMPT_TEMPLATE) + len(spec_text) + len(baseline_json)
    est_input_tokens = prompt_chars // 4  # ~4 chars/token
    if est_input_tokens * _INPUT_COST_PER_TOKEN > cost_cap_usd:
        elapsed = round((time.time() - t0) * 1000, 2)
        return baseline, {
            **receipt_base,
            "status": "fallback",
            "reason": "estimated_cost_over_cap",
            "est_input_tokens": est_input_tokens,
            "elapsed_ms": elapsed,
        }

    # Call the model
    try:
        client = _anthropic.Anthropic(api_key=resolved_key)
        user_msg = _USER_PROMPT_TEMPLATE.format(
            spec_text=spec_text,
            baseline_json=baseline_json,
            rag_section=rag_section,
        )
        system_prompt = _build_system_prompt(archetype=archetype, domain=domain)
        response = client.messages.create(
            model=_MODEL,
            max_tokens=_MAX_TOKENS,
            system=system_prompt,
            messages=[{"role": "user", "content": user_msg}],
        )
        raw_text = response.content[0].text if response.content else ""
        input_tokens = response.usage.input_tokens if response.usage else est_input_tokens
        output_tokens = response.usage.output_tokens if response.usage else 0
        actual_cost = (input_tokens + output_tokens) * _INPUT_COST_PER_TOKEN

    except Exception as exc:
        elapsed = round((time.time() - t0) * 1000, 2)
        logger.warning("spec_lift: model call failed: %s", exc)
        return baseline, {**receipt_base, "status": "fallback", "reason": str(exc), "elapsed_ms": elapsed}

    # Parse the JSON output
    try:
        # Strip any accidental markdown fences
        clean = re.sub(r"^```(?:json)?\s*", "", raw_text.strip(), flags=re.MULTILINE)
        clean = re.sub(r"\s*```$", "", clean, flags=re.MULTILINE).strip()
        lifted = json.loads(clean)
    except json.JSONDecodeError as exc:
        elapsed = round((time.time() - t0) * 1000, 2)
        logger.warning("spec_lift: JSON parse failed: %s — falling back to baseline", exc)
        return baseline, {
            **receipt_base,
            "status": "fallback",
            "reason": f"json_parse_error: {exc}",
            "raw_text_head": raw_text[:200],
            "elapsed_ms": elapsed,
        }

    # Apply the lift
    confidence = lifted.get("confidence", {})
    try:
        lifted_spec = _apply_lift(baseline, lifted, confidence)
    except Exception as exc:
        elapsed = round((time.time() - t0) * 1000, 2)
        logger.warning("spec_lift: apply_lift failed: %s", exc)
        return baseline, {**receipt_base, "status": "fallback", "reason": str(exc), "elapsed_ms": elapsed}

    # Cache the successful result
    _write_cache(cache_key, {
        "raw_json": json.dumps(lifted),
        "model": _MODEL,
        "rag_domains": [ex.get("domain") for ex in rag_examples],
    })

    elapsed = round((time.time() - t0) * 1000, 2)
    receipt = {
        **receipt_base,
        "status": "lifted",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "actual_cost_usd": round(actual_cost, 6),
        "elapsed_ms": elapsed,
        "pages_added": len(lifted_spec.pages) - len(baseline.pages),
        "confidence": confidence,
    }
    return lifted_spec, receipt


__all__ = ["lift_spec"]
