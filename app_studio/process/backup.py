"""process/backup.py — Backup / Verify / Restore (Process Enforcement Layer §12).

Protect the local operating system: capture missions, proof, packets, prompts, and doctrine into a
single tar.gz with a sha256 manifest; verify recomputes the manifest and confirms byte-for-byte
match; restore is DRY-RUN by default (lists what would be written, never overwrites silently).

Stdlib only (tarfile + hashlib). Deterministic manifest (sorted paths).
"""
from __future__ import annotations

import hashlib
import json
import tarfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Default capture set (the operating-system state worth protecting). Only those that exist are taken.
DEFAULT_DIRS = ("missions", "proof", "packets", "prompts", "docs/process", "artifacts/source-cards")
MANIFEST_NAME = "BACKUP_MANIFEST.json"


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def _iter_files(root: Path, dirs: Iterable[str]) -> list[Path]:
    out: list[Path] = []
    for d in dirs:
        base = root / d
        if base.is_dir():
            out.extend(sorted(p for p in base.rglob("*") if p.is_file()))
        elif base.is_file():
            out.append(base)
    return out


def build_manifest(root: str | Path, dirs: Iterable[str] = DEFAULT_DIRS) -> dict[str, Any]:
    r = Path(root)
    files = _iter_files(r, dirs)
    entries = {str(p.relative_to(r)): _sha256_file(p) for p in files}
    return {
        "createdAt": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "root": str(r), "fileCount": len(entries), "files": dict(sorted(entries.items())),
    }


@dataclass(frozen=True)
class BackupResult:
    archive: str
    file_count: int
    manifest_sha256: str


def create_backup(root: str | Path, out_path: str | Path,
                  dirs: Iterable[str] = DEFAULT_DIRS) -> BackupResult:
    r = Path(root)
    manifest = build_manifest(r, dirs)
    files = _iter_files(r, dirs)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w:gz") as tf:
        for p in files:
            tf.add(p, arcname=str(p.relative_to(r)))
        # embed the manifest as the last member
        manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
        info = tarfile.TarInfo(MANIFEST_NAME)
        info.size = len(manifest_bytes)
        import io
        tf.addfile(info, io.BytesIO(manifest_bytes))
    msha = hashlib.sha256(json.dumps(manifest["files"], sort_keys=True).encode("utf-8")).hexdigest()
    return BackupResult(archive=str(out), file_count=manifest["fileCount"], manifest_sha256=msha)


@dataclass(frozen=True)
class VerifyResult:
    ok: bool
    missing: tuple[str, ...] = field(default_factory=tuple)
    mismatched: tuple[str, ...] = field(default_factory=tuple)
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "missing": list(self.missing),
                "mismatched": list(self.mismatched), "detail": self.detail}


def verify_backup(archive: str | Path) -> VerifyResult:
    """Recompute every member's sha256 and confirm it matches the embedded manifest."""
    with tarfile.open(archive, "r:gz") as tf:
        names = tf.getnames()
        if MANIFEST_NAME not in names:
            return VerifyResult(False, detail=f"no {MANIFEST_NAME} in archive")
        manifest = json.loads(tf.extractfile(MANIFEST_NAME).read().decode("utf-8"))
        expected = manifest["files"]
        missing, mismatched = [], []
        present: dict[str, str] = {}
        for name in names:
            if name == MANIFEST_NAME:
                continue
            member = tf.extractfile(name)
            if member is None:
                continue
            present[name] = hashlib.sha256(member.read()).hexdigest()
        for path, want in expected.items():
            if path not in present:
                missing.append(path)
            elif present[path] != want:
                mismatched.append(path)
    ok = not missing and not mismatched
    detail = (f"verified {len(expected)} files" if ok
              else f"{len(missing)} missing, {len(mismatched)} mismatched")
    return VerifyResult(ok, tuple(missing), tuple(mismatched), detail)


def restore_dry_run(archive: str | Path, dest: str | Path) -> list[str]:
    """List the paths that WOULD be written under `dest` — never writes (the card: restore dry-run
    validates the backup). A real restore is a separate, explicit, confirmed action."""
    d = Path(dest)
    with tarfile.open(archive, "r:gz") as tf:
        return [str(d / n) for n in tf.getnames() if n != MANIFEST_NAME]


@dataclass(frozen=True)
class RestoreResult:
    written: tuple[str, ...]
    skipped_existing: tuple[str, ...]
    verified: bool

    def to_dict(self) -> dict[str, Any]:
        return {"written": list(self.written), "skippedExisting": list(self.skipped_existing),
                "verified": self.verified, "count": len(self.written)}


def restore_backup(archive: str | Path, dest: str | Path, *, force: bool = False,
                   verify_first: bool = True) -> RestoreResult:
    """REAL restore — extracts the archive under `dest`. DESTRUCTIVE: gated behind `force`.

    Safety (RIG Gate-D discipline — a restore overwrites real files):
      - verifies the archive's manifest first (a tampered archive is never restored);
      - NEVER overwrites an existing file unless `force=True` — without force, existing paths are
        skipped and reported, so a restore can't silently clobber newer work;
      - the CLI keeps dry-run as the default; this function is only reached on an explicit --force.
    """
    arc, d = Path(archive), Path(dest)
    if verify_first:
        v = verify_backup(arc)
        if not v.ok:
            raise ValueError(f"refusing to restore a backup that fails verification: {v.detail}")
    written: list[str] = []
    skipped: list[str] = []
    with tarfile.open(arc, "r:gz") as tf:
        for member in tf.getmembers():
            if member.name == MANIFEST_NAME or not member.isfile():
                continue
            target = d / member.name
            if target.exists() and not force:
                skipped.append(member.name)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                continue
            target.write_bytes(src.read())
            written.append(member.name)
    return RestoreResult(tuple(written), tuple(skipped), verified=verify_first)


__all__ = [
    "DEFAULT_DIRS", "MANIFEST_NAME", "BackupResult", "VerifyResult", "RestoreResult",
    "build_manifest", "create_backup", "verify_backup", "restore_dry_run", "restore_backup",
]
