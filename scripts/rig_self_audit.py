#!/usr/bin/env python3
"""scripts/rig_self_audit.py — the OS audits its own artifacts (dogfood).

Runs the DES (deterministic text scoring) over the repo's doctrine + process docs and the frozen
source cards, ranking each by RIG-L. A finished quality substrate should be willing to score itself:
this surfaces the weakest artifacts (low RIG-L = generic / shallow) so they can be strengthened, and
demonstrates `deviate score-text` on real content at scale.

    python3 scripts/rig_self_audit.py [--mode standard|doctrine] [--min 3.0] [--json]

Exit 0 always (audit is informational); use --strict to exit 1 if any audited doc is below --min.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app_studio.deviate.score_text import score_text  # noqa: E402

AUDIT_GLOBS = ("docs/process/*.md", "artifacts/source-cards/*.md", "README.md")


def audit(repo: Path, mode: str, min_rig_l: float) -> list[dict]:
    rows: list[dict] = []
    seen: set[Path] = set()
    for pattern in AUDIT_GLOBS:
        for p in sorted(repo.glob(pattern)):
            if p in seen or not p.is_file():
                continue
            seen.add(p)
            text = p.read_text(encoding="utf-8", errors="ignore")
            if len(text.split()) < 40:        # skip stubs — too short to score meaningfully
                continue
            r = score_text(text, mode=mode, tier="client")
            rows.append({"path": str(p.relative_to(repo)), "rigL": r["rigL"],
                         "label": r["rigLLabel"], "status": r["status"],
                         "belowMin": r["rigL"] < min_rig_l})
    rows.sort(key=lambda x: x["rigL"])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description="RIG self-audit (DES over the repo's own docs)")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--mode", default="standard", choices=["quick", "standard", "doctrine"])
    ap.add_argument("--min", type=float, default=3.0, help="RIG-L floor to flag")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any doc is below --min")
    args = ap.parse_args()

    rows = audit(Path(args.repo), args.mode, args.min)
    below = [r for r in rows if r["belowMin"]]
    if args.json:
        print(json.dumps({"mode": args.mode, "min": args.min, "count": len(rows),
                          "below": len(below), "rows": rows}, indent=2))
    else:
        print(f"RIG self-audit — DES {args.mode} mode, {len(rows)} docs (weakest first):\n")
        for r in rows:
            flag = " ⚠ BELOW" if r["belowMin"] else ""
            print(f"  RIG-L {r['rigL']:5.2f}  {r['label']:16} {r['path']}{flag}")
        print(f"\n{len(below)}/{len(rows)} below RIG-L {args.min}.")
    return 1 if (args.strict and below) else 0


if __name__ == "__main__":
    raise SystemExit(main())
