"""persona/registry.py — the signed persona registry with source precedence.

Master Build Card: "One registry (registries/persona_registry.yaml), source precedence
builtin < user-global < project-local < marketplace < rig-assigned." The registry is the
only place a persona id becomes resolvable to a harness — an id with no entry is unknown and
fails fast at spawn (loader.py enforces). The registry is content-signed so tampering shows.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import yaml

# Lowest → highest authority. A persona declared in a higher source overrides a lower one.
SOURCE_PRECEDENCE: tuple[str, ...] = (
    "builtin", "user-global", "project-local", "marketplace", "rig-assigned",
)


class PersonaNotFound(Exception):
    """Raised when a persona id has no registry entry — unknown personas fail fast."""


class RegistryInvalid(Exception):
    """Raised when the registry file is malformed or names an unknown source."""


@dataclass(frozen=True)
class RegistryEntry:
    persona_id: str
    source: str
    harness_dir: str


@dataclass(frozen=True)
class PersonaRegistry:
    entries: dict[str, RegistryEntry]  # id -> highest-precedence entry
    signature: str                     # sha256 of the registry file — the seal

    @classmethod
    def load(cls, registry_path: str | Path, *, root: str | Path | None = None) -> "PersonaRegistry":
        p = Path(registry_path)
        if not p.is_file():
            raise RegistryInvalid(f"no registry at {p}")
        raw = p.read_bytes()
        try:
            doc = yaml.safe_load(raw.decode("utf-8")) or {}
        except yaml.YAMLError as exc:
            raise RegistryInvalid(f"registry is not valid YAML: {exc}") from exc
        personas = doc.get("personas") or {}
        if not isinstance(personas, dict):
            raise RegistryInvalid("registry 'personas' must be a mapping")

        base = Path(root) if root is not None else p.parent
        resolved: dict[str, RegistryEntry] = {}
        for pid, spec in personas.items():
            if not isinstance(spec, dict) or "source" not in spec or "dir" not in spec:
                raise RegistryInvalid(f"persona {pid!r} needs 'source' and 'dir'")
            source = str(spec["source"])
            if source not in SOURCE_PRECEDENCE:
                raise RegistryInvalid(f"persona {pid!r} has unknown source {source!r}")
            hdir = str((base / spec["dir"]).resolve())
            entry = RegistryEntry(persona_id=str(pid), source=source, harness_dir=hdir)
            prev = resolved.get(str(pid))
            # Keep the highest-precedence entry when an id appears under multiple sources.
            if prev is None or _rank(source) >= _rank(prev.source):
                resolved[str(pid)] = entry
        return cls(entries=resolved, signature=hashlib.sha256(raw).hexdigest())

    def resolve(self, persona_id: str) -> RegistryEntry:
        """Return the registry entry for a persona id, or raise PersonaNotFound (fail-fast)."""
        entry = self.entries.get(persona_id)
        if entry is None:
            raise PersonaNotFound(
                f"persona {persona_id!r} is not in the registry — unknown personas fail fast at spawn")
        return entry

    def ids(self) -> tuple[str, ...]:
        return tuple(sorted(self.entries))


def _rank(source: str) -> int:
    return SOURCE_PRECEDENCE.index(source)
