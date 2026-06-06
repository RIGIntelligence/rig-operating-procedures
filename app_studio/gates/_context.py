"""_context.py — the shared GateContext every gate runs against.

Carries the generated artifact directory + identity, plus the canonical artifact
hash the gates bind to. Deterministic; no LLM; no network in the static gates.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

from ..determinism import artifact_tree_sha256


@dataclass(frozen=True)
class GateContext:
    """Immutable bundle of what a gate needs to verify a generated artifact."""

    target_dir: Path
    archetype: str
    owner: str
    spec_text: str = ""
    spec_hash: str = ""
    run_id: str = ""

    @property
    def server_dir(self) -> Path:
        return self.target_dir / "server"

    @property
    def has_backend(self) -> bool:
        return (self.server_dir / "app" / "main.py").exists()

    @property
    def has_frontend(self) -> bool:
        """A generated frontend tree is present iff its tsconfig.json exists at the
        artifact root (the scaffold writes tsconfig.json + src/ there). Mirrors
        has_backend; the frontend-build gate (G09) keys on this."""
        return (self.target_dir / "tsconfig.json").exists()

    def artifact_sha256(self) -> str:
        """The canonical byte hash the gate binds to (bound_to)."""
        return artifact_tree_sha256(self.target_dir)


class _Timer:
    """Tiny wall-clock timer for gate duration_ms (not part of any hash)."""

    def __enter__(self) -> "_Timer":
        self._t0 = time.time()
        self.ms = 0
        return self

    def __exit__(self, *exc) -> None:
        self.ms = int(round((time.time() - self._t0) * 1000))


__all__ = ["GateContext", "_Timer"]
