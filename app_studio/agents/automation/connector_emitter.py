"""connector_emitter.py — the typed connector framework, one adapter per integration.

Zone Z0 (control) → Z1 templates. §03.3.1 / §03.3.3 / A3-G15 / P4b: emits the integration
tier onto the A1 backend:

  - server/app/connectors/base.py        — the RIG-owned Connector protocol + the four
                                           structural guarantees (fail-closed, rate-limited,
                                           retry/backoff, secrets-by-reference)
  - server/app/connectors/__init__.py    — the connector registry (sorted, byte-stable)
  - server/app/connectors/{kind}.py      — one adapter per IntegrationSpec
  - server/.env.connectors.example       — KEYS-ONLY (no secret values; A3-G15)

Each adapter reads its credential BY REFERENCE from a deterministic env var NAME derived
from the integration kind (e.g. STRIPE → STRIPE_API_TOKEN); the VALUE never appears in any
emitted file. The rate-limit budget per kind is declared (no AI). A spec with no
integrations still gets the base framework + an empty (importable) registry, and a default
``webhook`` connector so the integration tier is always non-empty + valid.

Lane: D3-RIG-APP-STUDIO-V1 (P4b — A3 connector framework).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file

_SERVER = "server"
_CONNECTORS = f"{_SERVER}/app/connectors"

# Deterministic per-kind rate-limit budget (capacity, window_seconds). Declared, no AI.
# A kind not listed falls back to the conservative default.
_RATE_BUDGETS: dict[str, tuple[int, int]] = {
    "stripe": (25, 1),
    "email": (10, 1),
    "sms": (5, 1),
    "auth": (30, 1),
    "postgres": (50, 1),
    "supabase": (30, 1),
    "openai": (20, 1),
    "webhook": (10, 1),
}
_DEFAULT_BUDGET = (10, 1)


def _class_name(kind: str) -> str:
    """`stripe` -> `StripeConnector`; `sms` -> `SmsConnector` (deterministic)."""
    return "".join(part.capitalize() for part in kind.split("_")) + "Connector"


def _secret_env(kind: str) -> str:
    """The env var NAME (reference) for a kind's credential — never a value.
    e.g. `stripe` -> `STRIPE_API_TOKEN`. Deterministic + uppercase."""
    return f"{kind.upper()}_API_TOKEN"


def _connector_kinds(spec) -> list[str]:
    """The sorted, de-duplicated connector kinds from the spec's typed integrations.
    A spec with no integrations gets a single default ``webhook`` connector so the tier
    is always non-empty + importable. Pure: same spec → same list."""
    kinds: list[str] = []
    for integ in getattr(spec, "integrations", ()) or ():
        kind = getattr(getattr(integ, "kind", None), "value", None)
        if kind:
            kinds.append(kind)
    if not kinds:
        kinds = ["webhook"]
    return sorted(set(kinds))


def _connector_ctx(kind: str) -> dict:
    capacity, window = _RATE_BUDGETS.get(kind, _DEFAULT_BUDGET)
    return {
        "kind": kind,
        "module_name": kind,
        "class_name": _class_name(kind),
        "secret_env": _secret_env(kind),
        "rate_capacity": capacity,
        "rate_window_seconds": window,
    }


def emit(spec, target_dir: Path) -> list[str]:
    """Render the A3 connector framework into ``target_dir/server/app/connectors`` plus a
    keys-only connectors env. Returns sorted relative paths. Deterministic + secret-free."""
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    kinds = _connector_kinds(spec)
    connectors = [_connector_ctx(k) for k in kinds]

    # the RIG-owned base framework (fixed — no per-spec context).
    w(f"{_CONNECTORS}/base.py", render(env, "connectors/base.py.j2", {}))

    # one adapter per kind.
    for ctx in connectors:
        w(f"{_CONNECTORS}/{ctx['module_name']}.py", render(env, "connectors/connector.py.j2", ctx))

    # the registry (sorted, byte-stable).
    w(f"{_CONNECTORS}/__init__.py", render(env, "connectors/connectors_init.py.j2", {"connectors": connectors}))

    # keys-only connector env (A3-G15 — no secret values).
    w(f"{_SERVER}/.env.connectors.example", render(env, "connectors/connectors.env.example.j2", {"connectors": connectors}))

    return sorted(files)


__all__ = ["emit"]
