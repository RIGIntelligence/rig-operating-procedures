"""determinism.py — deterministic stamping + artifact hashing for reproducible builds.

The generation path must be byte-reproducible: same spec in -> same files out.
Wall-clock timestamps and random ids are the usual leaks. These helpers replace
them with content-derived, stable values and provide a path-independent hash of
the generated file tree so determinism is *provable*, not asserted.

Lane: D3-RIG-APP-STUDIO-V1 (Phase 0 — determinism substrate).
"""
from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path

# Path segments never included in the determinism hash: build output, vcs, caches,
# and the proof sidecar. `.rig/` holds the ProofPacket, which is ABOUT this hash and
# carries wall-clock fields — including it would be self-referential and break the
# byte-identical-replay guarantee, so it is excluded by construction.
_DEFAULT_EXCLUDES: tuple[str, ...] = ("node_modules", "dist", ".git", "__pycache__", ".rig")


def canonical_stamp(spec_hash: str) -> str:
    """A deterministic, content-derived stamp used in place of wall-clock time.

    Same spec -> same stamp, so generated docs stay byte-identical across runs.
    This is a version stamp (C3 spirit), not a timestamp. Raises on an empty
    spec_hash so the stamp can never silently collapse to a bare 'spec-'.
    """
    if not spec_hash:
        raise ValueError("canonical_stamp requires a non-empty spec_hash")
    return f"spec-{spec_hash}"


def _has_symlink_part(path: Path, root: Path) -> bool:
    """True if `path` itself, or any ancestor up to (but excluding) `root`, is a
    symlink. Used to keep the determinism hash inside the generated tree: a symlink
    can point at external/secret bytes and break path-independence."""
    current = path
    while current != root:
        if current.is_symlink():
            return True
        if current.parent == current:  # reached filesystem root without hitting `root`
            break
        current = current.parent
    return False


def artifact_tree_sha256(
    target_dir: Path,
    exclude_names: Iterable[str] = _DEFAULT_EXCLUDES,
) -> str:
    """Path-independent SHA-256 over every generated file's relative path + bytes.

    Walks ``target_dir`` in sorted order, skipping any path whose parts intersect
    ``exclude_names`` and any symlink (or file beneath a symlinked dir). The digest
    depends only on file contents and their position relative to ``target_dir`` —
    not the absolute path — so two builds of the same spec into different
    directories hash equal iff their file trees are identical. This is the real
    C1/C2-Tier-1 determinism proof.

    Raises FileNotFoundError if ``target_dir`` does not exist, so "nothing was
    built" surfaces as an error rather than the SHA-256 of an empty tree.
    """
    target_dir = Path(target_dir)
    if not target_dir.exists():
        raise FileNotFoundError(f"artifact_tree_sha256: target_dir does not exist: {target_dir}")
    excludes = set(exclude_names)
    digest = hashlib.sha256()
    files = sorted(
        p
        for p in target_dir.rglob("*")
        if p.is_file()
        and not p.is_symlink()
        and not (excludes & set(p.relative_to(target_dir).parts))
        and not _has_symlink_part(p, target_dir)
    )
    for path in files:
        rel = path.relative_to(target_dir).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


__all__ = ["canonical_stamp", "artifact_tree_sha256"]
