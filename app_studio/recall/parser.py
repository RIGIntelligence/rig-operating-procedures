"""recall/parser.py — Parse Recall markdown export files.

Each doc has YAML frontmatter (title, tags, createdAt, updatedAt)
followed by markdown body. Returns structured VaultDoc objects.

Recall export path is configured via RECALL_EXPORT_PATH env var or
the default Downloads path.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

_DEFAULT_EXPORT_DIR = (
    Path.home() / "Downloads" / "Recall_export_2026-06-09T21-54-09"
)

_RECALL_EXPORT_PATH_ENV = "RECALL_EXPORT_PATH"


@dataclass(frozen=True)
class VaultDoc:
    filename: str
    title: str
    tags: tuple[str, ...]
    content: str  # full body (markdown, stripped of frontmatter)


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """Split YAML frontmatter from body. Returns ({key: value}, body)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm_block = text[3:end].strip()
    body = text[end + 4:].lstrip("\n")
    meta: dict = {}
    # Parse title
    m = re.search(r'^title:\s*(.+)$', fm_block, re.MULTILINE)
    if m:
        meta["title"] = m.group(1).strip().strip('"\'')
    # Parse tags list
    tags_match = re.search(r'^tags:(.*?)(?=\n\S|\Z)', fm_block, re.DOTALL | re.MULTILINE)
    tags: list[str] = []
    if tags_match:
        raw_tags = tags_match.group(1)
        tags = re.findall(r'[-*]\s*"?([^"\n]+)"?', raw_tags)
    meta["tags"] = [t.strip() for t in tags]
    return meta, body


def parse_doc(path: Path) -> VaultDoc:
    """Parse a single Recall export markdown file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    meta, body = _parse_frontmatter(text)
    title = meta.get("title") or path.stem
    tags = tuple(meta.get("tags", []))
    return VaultDoc(
        filename=path.name,
        title=title,
        tags=tags,
        content=body.strip(),
    )


def iter_docs(export_dir: Path | None = None) -> Iterator[VaultDoc]:
    """Yield all VaultDoc objects from the export directory."""
    if export_dir is None:
        env_path = os.environ.get(_RECALL_EXPORT_PATH_ENV, "")
        export_dir = Path(env_path) if env_path else _DEFAULT_EXPORT_DIR
    if not export_dir.exists():
        return
    for md_file in sorted(export_dir.glob("*.md")):
        try:
            yield parse_doc(md_file)
        except Exception:
            continue


def load_all(export_dir: Path | None = None) -> list[VaultDoc]:
    """Load all docs into a list."""
    return list(iter_docs(export_dir))


__all__ = ["VaultDoc", "parse_doc", "iter_docs", "load_all"]
