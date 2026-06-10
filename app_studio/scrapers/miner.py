"""scrapers/miner.py — Extract structured domain hints from TSX source code.

Takes raw TypeScript/TSX content + archetype label and produces a hints
dict that matches the corpus.py hints schema (stat_labels, table_columns, etc.).

This is deterministic — no LLM calls.
"""
from __future__ import annotations

import re
from typing import Optional


_STAT_LABEL_PATTERNS = [
    r'"([A-Z][a-zA-Z ]{3,30})":\s*\d',       # "Revenue": 1234
    r'label:\s*"([A-Z][a-zA-Z ]{3,25})"',     # label: "Total Users"
    r'title:\s*"([A-Z][a-zA-Z ]{3,25})"',     # title: "Active Accounts"
]

_COLUMN_PATTERNS = [
    r'header:\s*[\'"]([A-Za-z][a-zA-Z ]{2,20})[\'"]',    # header: "Name"
    r'accessorKey:\s*[\'"]([a-z_]{2,20})[\'"]',            # accessorKey: "email"
    r'\{key:\s*[\'"]([a-z_]{2,20})[\'"]',                  # {key: "status"
]

_FIELD_PATTERNS = [
    r'name:\s*[\'"]([a-z_]{2,20})[\'"]',      # name: "email"
    r'placeholder:\s*[\'"]([A-Za-z].*?)[\'"]',  # placeholder: "Enter email"
]


def _extract_stat_labels(content: str, max_n: int = 4) -> list[str]:
    labels: list[str] = []
    for pat in _STAT_LABEL_PATTERNS:
        for m in re.finditer(pat, content):
            val = m.group(1).strip()
            if val not in labels and len(val) < 30:
                labels.append(val)
            if len(labels) >= max_n:
                break
    return labels[:max_n]


def _extract_columns(content: str, max_n: int = 5) -> list[str]:
    cols: list[str] = []
    for pat in _COLUMN_PATTERNS:
        for m in re.finditer(pat, content):
            val = m.group(1).strip()
            if val not in cols and len(val) < 25:
                cols.append(val)
            if len(cols) >= max_n:
                break
    return cols[:max_n]


def _extract_fields(content: str, max_n: int = 4) -> list[str]:
    fields: list[str] = []
    for pat in _FIELD_PATTERNS:
        for m in re.finditer(pat, content):
            val = m.group(1).strip()
            if val not in fields and len(val) < 25 and not val.startswith("$"):
                fields.append(val)
            if len(fields) >= max_n:
                break
    return fields[:max_n]


def _extract_keywords(content: str, path_hint: str = "", max_n: int = 15) -> list[str]:
    """Extract domain keywords from identifiers and string literals."""
    kw_candidates: list[str] = []
    # JSX component names (PascalCase)
    for m in re.finditer(r'<([A-Z][a-zA-Z]{2,20})', content):
        kw_candidates.append(m.group(1).lower())
    # Import specifiers
    for m in re.finditer(r'from\s+[\'"]([^\'"\s]+)[\'"]', content):
        parts = m.group(1).replace("-", " ").replace("/", " ").split()
        kw_candidates.extend(p.lower() for p in parts if len(p) >= 3)
    # Path hint words
    if path_hint:
        kw_candidates.extend(
            w.lower() for w in re.split(r'[/_.-]', path_hint) if len(w) >= 3
        )
    # Deduplicate, drop stopwords
    stop = {"the", "use", "get", "set", "app", "react", "tsx", "jsx", "from",
            "export", "import", "default", "const", "function", "interface"}
    seen: set[str] = set()
    result: list[str] = []
    for kw in kw_candidates:
        if kw not in stop and kw not in seen and kw.isalpha():
            seen.add(kw)
            result.append(kw)
        if len(result) >= max_n:
            break
    return result


def extract_hints(content: str, archetype: str, path_hint: str = "") -> dict:
    """Extract hints dict from raw TSX content."""
    keywords = _extract_keywords(content, path_hint)
    hints: dict = {"keywords": keywords}
    if archetype == "dashboard":
        stat_labels = _extract_stat_labels(content)
        if stat_labels:
            hints["stat_labels"] = stat_labels
    elif archetype in ("datatable", "kanban"):
        cols = _extract_columns(content)
        if cols:
            hints["table_columns"] = cols
    elif archetype == "settings":
        fields = _extract_fields(content)
        if fields:
            hints["form_fields"] = fields
    return hints


def extract_hints_from_name(name: str, archetype: str) -> dict:
    """Produce minimal hints from a component name (when no source is available)."""
    words = re.split(r"[-_]", name.lower())
    keywords = [w for w in words if len(w) >= 3]
    return {"keywords": keywords}


__all__ = ["extract_hints", "extract_hints_from_name"]
