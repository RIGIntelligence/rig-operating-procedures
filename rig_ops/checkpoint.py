"""checkpoint.py — operational single-writer checkpoint memory (the MiMo Cycle/Rebuild
architecture made runnable). Doctrine: docs/authored-experience/build-cards/bc-cyclic-memory.md.

This is the real, testable core: write the 11-field checkpoint, read it back to seed a
rebuild, decide WHEN to checkpoint (20/45/70%), and promote an observation L1->L2 only
after it stabilizes across checkpoints AND carries evidence (the write-gate).

Single-writer: callers should run exactly one writer per session_dir. The module enforces
the schema and the promotion gate; it does not spawn the subagent (the runtime does that).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# The fixed 11-field schema. Order is stable so a rebuild knows exactly where to look.
CHECKPOINT_FIELDS: tuple[str, ...] = (
    "current_intent",
    "next_action",
    "working_constraints",
    "task_tree",
    "current_work",
    "involved_files",
    "cross_task_discoveries",
    "errors_and_fixes",
    "runtime_state",
    "design_decisions",
    "misc_notes",
)

# Extract EARLY: checkpoints fire far below the ceiling, never at it.
CHECKPOINT_SCHEDULE: tuple[float, ...] = (0.20, 0.45, 0.70)

CHECKPOINT_FILE = "checkpoint.md"


class SchemaError(ValueError):
    """A checkpoint is missing one or more of the 11 required fields."""


class PromotionRefused(ValueError):
    """A promotion to the project layer was attempted without stabilization or evidence."""


def due_checkpoints(utilization: float, already_done: int) -> bool:
    """True iff a new checkpoint is due at this window utilization (0..1), given how many
    have already fired. Implements the 20/45/70 early-extraction schedule."""
    reached = sum(1 for t in CHECKPOINT_SCHEDULE if utilization >= t)
    return reached > already_done


def write_checkpoint(session_dir: str | Path, fields: dict) -> Path:
    """Write the 11-field checkpoint for this session (single-writer). Raises SchemaError
    if any field is missing — a free-form note is not a checkpoint."""
    missing = [f for f in CHECKPOINT_FIELDS if f not in fields or fields[f] in (None, "")]
    if missing:
        raise SchemaError(f"checkpoint missing required fields: {missing}")
    d = Path(session_dir)
    d.mkdir(parents=True, exist_ok=True)
    lines = ["# checkpoint.md", "<!-- single-writer; 11-field schema; do not hand-edit -->", ""]
    for f in CHECKPOINT_FIELDS:
        title = f.replace("_", " ").title()
        lines.append(f"## {title}")
        lines.append(str(fields[f]).rstrip())
        lines.append("")
    path = d / CHECKPOINT_FILE
    path.write_text("\n".join(lines))
    return path


def read_checkpoint(session_dir: str | Path) -> dict:
    """Parse a checkpoint.md back into its 11 fields (for seeding a rebuild)."""
    path = Path(session_dir) / CHECKPOINT_FILE
    if not path.exists():
        return {}
    out: dict[str, str] = {}
    cur: Optional[str] = None
    buf: list[str] = []
    title_to_field = {f.replace("_", " ").title(): f for f in CHECKPOINT_FIELDS}
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            if cur:
                out[cur] = "\n".join(buf).strip()
            cur = title_to_field.get(line[3:].strip())
            buf = []
        elif cur is not None:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf).strip()
    return out


@dataclass
class PromotionLog:
    """Tracks how many checkpoints each observation has appeared in (stabilization)."""
    seen: dict[str, int] = field(default_factory=dict)

    def observe(self, key: str) -> int:
        self.seen[key] = self.seen.get(key, 0) + 1
        return self.seen[key]

    def stabilized(self, key: str, threshold: int = 2) -> bool:
        return self.seen.get(key, 0) >= threshold


def promote(
    observation: str,
    evidence: list[str],
    project_memory: str | Path,
    log: PromotionLog,
    threshold: int = 2,
) -> bool:
    """Promote an observation session->project (L1->L2) ONLY if it has stabilized across
    >= threshold checkpoints AND carries evidence (the write-gate). Appends to MEMORY.md.
    Raises PromotionRefused otherwise — no silent ungated writes."""
    if not log.stabilized(observation, threshold):
        raise PromotionRefused(
            f"'{observation[:60]}...' seen {log.seen.get(observation, 0)}x < {threshold} — not stabilized")
    if not evidence:
        raise PromotionRefused(f"'{observation[:60]}...' has no evidence — L2 write is gate-blocked")
    mem = Path(project_memory)
    mem.parent.mkdir(parents=True, exist_ok=True)
    stamp = "; ".join(evidence)
    line = f"- {observation}  \n  _evidence: {stamp}_\n"
    with mem.open("a") as fh:
        fh.write(line)
    return True


def _main(argv: Optional[list[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="rig_ops.checkpoint",
                                 description="Operational single-writer checkpoint memory.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write", help="write a checkpoint from a JSON file of the 11 fields")
    w.add_argument("session_dir")
    w.add_argument("fields_json", help="path to a JSON object with the 11 fields")
    r = sub.add_parser("read", help="read a checkpoint back as JSON")
    r.add_argument("session_dir")
    d = sub.add_parser("due", help="is a checkpoint due? prints true/false")
    d.add_argument("utilization", type=float)
    d.add_argument("done", type=int)
    args = ap.parse_args(argv)
    if args.cmd == "write":
        fields = json.loads(Path(args.fields_json).read_text())
        print(str(write_checkpoint(args.session_dir, fields)))
    elif args.cmd == "read":
        print(json.dumps(read_checkpoint(args.session_dir), indent=2))
    elif args.cmd == "due":
        print(str(due_checkpoints(args.utilization, args.done)).lower())
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
