"""billing_emitter.py — the own deterministic Stripe billing template (D1).

Zone Z0 → Z1 templates. §03.4 / D1: RIG owns the Stripe payment path end-to-end as an
MIT template, NOT a paywalled dependency. This emitter renders, into the A4 backend:

  - server/app/routers/billing.py        — checkout / webhook(verify) / portal (DET path)
  - server/app/services/billing_service.py — the one thin AI slot A4-S1 (webhook
                                            event -> tenant-state, idempotent, fail-closed)
  - server/.env.billing.example          — KEYS ONLY (no secret values; ISC-9)

and into the A4 frontend:

  - frontend/app/billing/page.tsx        — the billing surface, consuming the typed client

Everything is deterministic: same spec -> byte-identical billing module. No key, price
id, or webhook secret literal ever appears (secrets by reference from the environment).

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS billing).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file

_SERVER = "server"


def emit(spec, target_dir: Path) -> list[str]:
    """Render the A4 billing module (backend path + frontend surface + keys-only env).

    Returns the sorted relative paths written. Deterministic + secret-free.
    """
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    app_name = getattr(spec, "name", "App")

    # Backend: the deterministic Stripe path + the A4-S1 state mapper.
    w(f"{_SERVER}/app/routers/billing.py", render(env, "billing/billing_router.py.j2", {}))
    w(f"{_SERVER}/app/services/billing_service.py", render(env, "billing/billing_service.py.j2", {}))

    # Keys-only billing env (ISC-9): no secret values.
    w(f"{_SERVER}/.env.billing.example", render(env, "billing/billing.env.example.j2", {}))

    # Frontend billing surface (consumes the generated typed client).
    w("frontend/app/billing/page.tsx", render(env, "frontend/billing_page.tsx.j2", {"app_name": app_name}))

    return sorted(files)


__all__ = ["emit"]
