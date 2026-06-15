"""registry.py — the canonical catalog of RIG Operating Procedures.

One source of truth for the CLI, the MCP server, and discovery. Each procedure is
either a BUILDER (bridges to the app_studio full-stack generator and emits running
code) or an AUTHOR (a harness/loop that produces a decision, post, analysis, or plan —
no codegen). Doctrine for each lives under docs/authored-experience/.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

REPO = Path(__file__).resolve().parent.parent
AE = "docs/authored-experience"


@dataclass(frozen=True)
class Procedure:
    name: str
    kind: str               # "builder" | "author"
    archetype: Optional[str]  # generator archetype for builders (None = frontend-only); None for authors
    doctrine: str           # repo-relative path to the doctrine card
    command: str            # repo-relative path to the slash-command file
    summary: str            # one line: when to use it


# kind=builder → `rig build <name> "<spec>"` emits a full-stack tree via rig_ops.fullstack
# kind=author  → `rig doctrine <name>` prints the harness+loop for an agent to run
PROCEDURES: tuple[Procedure, ...] = (
    # ---- builders (emit running code) ----
    Procedure("app-arc", "builder", "a4", f"{AE}/vehicle-cards/vc2-experience-is-app.md",
              ".claude/commands/app-arc.md",
              "Protagonist-journey app -> full SaaS (FastAPI + React + auth + billing)."),
    Procedure("build-slice", "builder", "a1", f"{AE}/build-cards/bc-hermes-app-build.md",
              ".claude/commands/build-slice.md",
              "One capability slice -> targeted FastAPI backend (model + endpoint + migration)."),
    Procedure("process-design", "builder", "a3", f"{AE}/vehicle-cards/vc3-outcome-is-process.md",
              ".claude/commands/process-design.md",
              "Scored process -> automation/scheduler webapp."),
    Procedure("website-arc", "builder", None, f"{AE}/vehicle-cards/vc1-story-is-website.md",
              ".claude/commands/website-arc.md",
              "Visitor-journey scenes -> marketing/landing frontend (frontend-only)."),
    Procedure("interaction-score", "builder", None, f"{AE}/vehicle-cards/vc4-feeling-is-interaction.md",
              ".claude/commands/interaction-score.md",
              "Foley/interaction layer -> frontend component states (frontend-only)."),
    Procedure("business-os-intake", "builder", "a1", f"{AE}/build-cards/bc-business-os.md",
              ".claude/commands/business-os-intake.md",
              "12-part company model -> backend data model (entities only)."),
    # ---- authors (harness/loop, no codegen) ----
    Procedure("ae", "author", None, f"{AE}/00-ROOT-DOCTRINE.md", ".claude/commands/ae.md",
              "Dispatcher: route a request to the right procedure."),
    Procedure("doctrine-check", "author", None, f"{AE}/00-ROOT-DOCTRINE.md",
              ".claude/commands/doctrine-check.md", "Score an artifact ALIVE/DEAD/NEEDS-VALLEY."),
    Procedure("arc", "author", None, f"{AE}/00-ROOT-DOCTRINE.md", ".claude/commands/arc.md",
              "Author a 3-act transformation arc with an explicit valley."),
    Procedure("strategy-run", "author", None, f"{AE}/studio-cards/sc-strategy-doctrine.md",
              ".claude/commands/strategy-run.md",
              "Conviction-to-commitment decision harness with a mandatory red-team."),
    Procedure("gtm-run", "author", None, f"{AE}/studio-cards/sc-gtm-doctrine.md",
              ".claude/commands/gtm-run.md", "Buyer-conviction GTM harness with the JEPA gate."),
    Procedure("linkedin-run", "author", None, f"{AE}/studio-cards/sc-linkedin-doctrine.md",
              ".claude/commands/linkedin-run.md", "Belief-shift post with friction valley + first comment."),
    Procedure("phronema-ingest", "author", None, f"{AE}/build-cards/bc-phronema.md",
              ".claude/commands/phronema-ingest.md", "Trust-arc knowledge ingestion with provenance gates."),
    Procedure("perspective-blend", "author", None, f"{AE}/build-cards/bc-perspective-engine.md",
              ".claude/commands/perspective-blend.md", "COINVENT blending -> the signature question."),
    Procedure("hermes-doc", "author", None, f"{AE}/vehicle-cards/vc6-collaboration-is-director.md",
              ".claude/commands/hermes-doc.md", "Director-mode: name genre, design arc, reject off-genre."),
    # ---- memory architecture ----
    Procedure("checkpoint-cycle", "author", None, f"{AE}/build-cards/bc-cyclic-memory.md",
              ".claude/commands/checkpoint-cycle.md",
              "Run an unbounded session as rebuilt windows: single-writer 11-field checkpoints at 20/45/70%, gated promotion."),
    # ---- Tier-1 COINVENT collision procedures ----
    Procedure("knowledge-immune-system", "author", None, f"{AE}/intelligence/coinvent-15-design.md",
              ".claude/commands/knowledge-immune-system.md",
              "Ingest with autoimmunity control: tell a genuine contradiction from over-rejection of valid info resembling a past contaminant."),
    Procedure("phase-retrieval", "author", None, f"{AE}/intelligence/coinvent-15-design.md",
              ".claude/commands/phase-retrieval.md",
              "Recover the unmeasurable belief structure behind observed behavior (the phase problem) via constraints."),
    Procedure("projection-lie-ledger", "author", None, f"{AE}/intelligence/coinvent-25-design.md",
              ".claude/commands/projection-lie-ledger.md",
              "Name which property each design/page choice preserves and which it lies about (you can't preserve all at once)."),
    Procedure("session-apoptosis", "author", None, f"{AE}/intelligence/coinvent-25-design.md",
              ".claude/commands/session-apoptosis.md",
              "Schedule a session to self-terminate before it degrades, protecting the work from silent context rot."),
    Procedure("sealed-verdict-gate", "author", None, f"{AE}/intelligence/coinvent-25-design.md",
              ".claude/commands/sealed-verdict-gate.md",
              "Commit an approval decision (hash) before revealing the artifact, so the verdict can't be retrofitted."),
    Procedure("stare-decisis-packet", "author", None, f"{AE}/intelligence/coinvent-50-design.md",
              ".claude/commands/stare-decisis-packet.md",
              "Treat a ProofPacket as precedent: cite or distinguish prior packets; overturning carries a burden."),
    Procedure("cut-detector", "author", None, f"{AE}/intelligence/coinvent-50-design.md",
              ".claude/commands/cut-detector.md",
              "Tell a harmless refactor (deformation) from a real regression (cut) via a dependency-graph knot-hash."),
    Procedure("myelin-ledger", "author", None, f"{AE}/intelligence/coinvent-50-design.md",
              ".claude/commands/myelin-ledger.md",
              "Insulate memories that change outcomes (faster recall), prune zero-effect ones (ProofPacket-gated)."),
    # ---- QA / verification (continuous proof engine) ----
    Procedure("sentinel", "author", None, f"{AE}/build-cards/bc-sentinel.md",
              ".claude/commands/sentinel.md",
              "Continuous-QA proof engine (Ito interception x TestSprite self-heal): exercise impacted flows, classify bug|flake|drift, heal-but-never-hide, seal a proof artifact, gate the merge."),
    Procedure("sentinel-harness", "author", None, f"{AE}/build-cards/bc-sentinel.md",
              ".claude/commands/sentinel-harness.md",
              "Goal-locked converge loop around /sentinel: lock a Goal Card, run until the done-test is proven (verified, not counted) or caps/STOP-gates fire. Backs the 4-layer memory in 0008_sentinel_memory.sql."),
)

_BY_NAME = {p.name: p for p in PROCEDURES}


def get(name: str) -> Optional[Procedure]:
    return _BY_NAME.get(name)


def builders() -> list[Procedure]:
    return [p for p in PROCEDURES if p.kind == "builder"]


def authors() -> list[Procedure]:
    return [p for p in PROCEDURES if p.kind == "author"]


def doctrine_text(name: str) -> str:
    p = get(name)
    if not p:
        raise KeyError(name)
    path = REPO / p.command
    if not path.exists():
        path = REPO / p.doctrine
    return path.read_text() if path.exists() else f"(doctrine file not found for {name})"
