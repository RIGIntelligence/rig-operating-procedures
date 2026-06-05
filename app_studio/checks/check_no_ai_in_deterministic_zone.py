"""check_no_ai_in_deterministic_zone.py — the B1/B2/B15 static-import lint (MF-3).

Enforces invariant **B1** of the det/prob boundary
(docs/iqrsqpi/02-spec/02-det-prob-boundary.md §1, §10):

    "No model-client import is reachable from Z0 modules
     (generator / control / verification)."

Z0 is the DETERMINISTIC zone — the generator core, the control path, and the
verification gate. Per §0 and the §1 zone table, AI authorship and runtime AI
dependencies are FORBIDDEN — hard. The LLM is a compile-time tool that may only
fill a pre-shaped Z2 hole; it may never appear in the code that decides WHAT to
build, HOW to wire it, or WHETHER it passed.

This lint is the guard that must exist *before* the first LLM-client commit
(MF-3 in 00-MASTER-SPEC.md): the most dangerous commit in the whole studio is
the first one that adds an AI client. It scans the declared Z0 modules with the
AST (not regex — comments and string literals can never false-positive) and
fails with exit code 1 plus a named-offender report if any forbidden AI-client
import appears in, or is transitively reached from, a Z0 module.

This module is itself Z0. It imports only the standard library. It never imports
an AI client. Running it on a clean tree exits 0.

Run directly:
    python3 -m app_studio.checks.check_no_ai_in_deterministic_zone

Or call ``run()`` / ``scan_zone()`` from the regression suite.
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass, field
from pathlib import Path

# ─── The DETERMINISTIC zone (Z0) module set — declared, not discretionary ──────
#
# Source of truth: 02-det-prob-boundary.md §0 ("directly enforceable against the
# current code: spec_parser.py, scaffold_generator.py, component_emitter.py,
# route_builder.py, and determinism.py contain no LLM call today") and the §1
# zone table Z0 row ("studio.py pipeline, determinism.py, the verification gate,
# schema codegen, the tool registry contracts/tool_registry.py, the spec parser").
#
# Paths are relative to the app_studio package root. Every file here is a member
# of the Z0 control / generation / verification path where AI-client imports are
# FORBIDDEN — hard. As Z2 slot-fill and the verification gate are built, add the
# new control-path modules (completion_cache verifier, the gate runner, schema
# codegen) here so the guard grows with the surface it protects.
Z0_MODULES: tuple[str, ...] = (
    # generator core / pipeline
    "studio.py",
    "base.py",
    "cli.py",
    "__main__.py",
    "paperclip_route.py",
    # deterministic spec → structure agents (§0 named set)
    "agents/spec_parser.py",
    "agents/scaffold_generator.py",
    "agents/component_emitter.py",
    "agents/route_builder.py",
    "agents/deploy_advisor.py",
    "agents/readme_writer.py",
    # A4_SAAS full-stack composition (P4a) — Z0 control + Z1 template emitters.
    "agents/saas/__init__.py",
    "agents/saas/_render.py",
    "agents/saas/openapi_ts_client_emitter.py",
    "agents/saas/frontend_emitter.py",
    "agents/saas/billing_emitter.py",
    "agents/saas/owner_overlay.py",
    # A3_AUTOMATION composition (P4b) — Z0 control + Z1 template emitters.
    "agents/automation/__init__.py",
    "agents/automation/_render.py",
    "agents/automation/worker_emitter.py",
    "agents/automation/connector_emitter.py",
    "agents/automation/control_ui_emitter.py",
    "agents/automation/owner_overlay.py",
    # A2_AI_PRODUCT composition (P4c) — Z0 control + Z1 template emitters. The runtime
    # AI-client code lives ONLY in the emitted templates/ai_product/* (Z1 OUTPUT); every
    # GENERATOR module below is Z0 and MUST be AI-free (B1/B15 / D4). The most dangerous
    # surface in the studio — the AI-product generator — is held clean by this lint.
    "agents/ai_product/__init__.py",
    "agents/ai_product/_render.py",
    "agents/ai_product/ai_service_emitter.py",
    "agents/ai_product/eval_harness_emitter.py",
    "agents/ai_product/ai_surface_emitter.py",
    "agents/ai_product/owner_overlay.py",
    # P5 OPERATE lane — the dormant ops-bundle generator (Z0 control + Z1 emitters) and
    # the arm/disarm/arm-status verbs. Generation + arming are AI-free by construction; this
    # lint holds the operate lane on the deterministic floor (arming is the only outward
    # concept and even it makes no model call).
    "agents/operate/__init__.py",
    "agents/operate/_render.py",
    "agents/operate/_pins.py",
    "agents/operate/_ctx.py",
    "agents/operate/dockerfile_emitter.py",
    "agents/operate/compose_emitter.py",
    "agents/operate/iac_emitter.py",
    "agents/operate/ci_emitter.py",
    "agents/operate/monitoring_emitter.py",
    "agents/operate/backup_emitter.py",
    "agents/operate/ops_manifest.py",
    "operate/__init__.py",
    "operate/arm.py",
    # P6 cloud TARGET adapter system — the provider-agnostic floor + the golden-path / escape-
    # hatch adapters + the registry. Z0 control + Z1 template emitters. The floor hardcodes NO
    # provider and NO adapter imports an AI client or a provider SDK (it RENDERS config, never
    # calls a cloud). This lint holds the cloud fork on the deterministic floor.
    "agents/targets/__init__.py",
    "agents/targets/base.py",
    "agents/targets/_render.py",
    "agents/targets/_ctx.py",
    "agents/targets/registry.py",
    "agents/targets/floor.py",
    "agents/targets/fly.py",
    "agents/targets/aws.py",
    # verification / determinism / control contracts
    "determinism.py",
    "smoke.py",
    "contracts/tool_registry.py",
    # the checks themselves are Z0 control code
    "checks/check_no_ai_in_deterministic_zone.py",
    # the verification gate / regression runner
    "regression/run_all.py",
)

# ─── Forbidden AI-client top-level modules ─────────────────────────────────────
#
# A Z0 module may not import (directly or transitively, by declaration) any of
# these. "httpx-to-LLM" can't be detected by import name alone — a bare `httpx`
# import is legitimate plumbing — so httpx is NOT blanket-banned here; instead the
# named LLM SDKs and gateways are. (A future Z2 egress check enforces the no-LLM-
# endpoint rule at the network layer; this lint enforces it at the import layer.)
FORBIDDEN_AI_MODULES: frozenset[str] = frozenset(
    {
        "anthropic",
        "openai",
        "litellm",
        "cohere",
        "replicate",
        "ollama",
        "google.generativeai",
        "google.genai",
        "vertexai",
        "mistralai",
        "groq",
        "together",
        "huggingface_hub",
        "transformers",
        "langchain",
        "langchain_core",
        "langchain_community",
        "llama_index",
        "llama_cpp",
        "guidance",
        "instructor",
        "boto3.client.bedrock",  # defensive; bedrock-runtime is the LLM surface
        "anthropic_bedrock",
        "anthropic_vertex",
    }
)


@dataclass(frozen=True)
class Offense:
    """A single forbidden AI-client import found in a Z0 module."""

    module_rel: str  # Z0 module path relative to package root, e.g. "studio.py"
    lineno: int
    imported: str  # the offending import target, e.g. "openai" / "anthropic.Client"
    forbidden_root: str  # the matched forbidden module, e.g. "openai"
    via: str = ""  # transitive-reach trail, e.g. "studio.py -> helper.py" ("" if direct)


@dataclass
class ScanResult:
    package_root: Path
    scanned: list[str] = field(default_factory=list)  # Z0 modules actually scanned
    missing: list[str] = field(default_factory=list)  # declared but absent on disk
    offenses: list[Offense] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not self.offenses


# ─── Import extraction (AST — comments/strings can never false-positive) ───────


def _forbidden_root(dotted: str) -> str | None:
    """Return the forbidden root a dotted module name resolves to, else None.

    Matches a forbidden entry if the imported name equals it OR is a submodule of
    it ("openai.types" matches "openai"). The longest matching forbidden entry
    wins so that a specific entry ("google.generativeai") is reported precisely.
    """
    best: str | None = None
    for forbidden in FORBIDDEN_AI_MODULES:
        if dotted == forbidden or dotted.startswith(forbidden + "."):
            if best is None or len(forbidden) > len(best):
                best = forbidden
    return best


@dataclass(frozen=True)
class _ImportRef:
    """One import target extracted from a module's AST.

    ``absolute`` is the dotted external name to forbidden-match against (None for a
    relative import — a relative import can never be an external AI client).
    ``relative_level`` / ``relative_module`` / ``relative_names`` carry the data
    needed to resolve a first-party relative import to a sibling file for the
    transitive sweep.
    """

    lineno: int
    absolute: str | None
    relative_level: int = 0
    relative_module: str | None = None
    relative_names: tuple[str, ...] = ()


def _iter_imports(tree: ast.AST) -> list[_ImportRef]:
    """Yield an :class:`_ImportRef` for every import target in the AST.

    Covers ``import a.b`` / ``import a as b`` (absolute), ``from a.b import c``
    (absolute), and relative forms ``from . import x`` / ``from .pkg import y`` /
    ``from ..pkg import z``. Absolute targets are forbidden-matched; relative ones
    are recorded for local resolution only (they are internal by definition).
    """
    found: list[_ImportRef] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append(_ImportRef(lineno=node.lineno, absolute=alias.name))
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative import — internal, resolve for the sweep
                found.append(
                    _ImportRef(
                        lineno=node.lineno,
                        absolute=None,
                        relative_level=node.level,
                        relative_module=node.module,
                        relative_names=tuple(a.name for a in node.names),
                    )
                )
            elif node.module is not None:
                # absolute `from a.b import c` — `a.b` is what matters
                found.append(_ImportRef(lineno=node.lineno, absolute=node.module))
    return found


def _parse(path: Path) -> ast.AST | None:
    try:
        return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (SyntaxError, UnicodeDecodeError):
        return None


def _local_import_target(dotted: str, package_root: Path, package_name: str) -> Path | None:
    """Resolve an absolute import to a local .py file inside this package, else None.

    Used for the transitive sweep: if a Z0 module imports a sibling app_studio
    module, that sibling is also part of the reachable control path and must be
    checked too. Only resolves first-party (``app_studio.*``) imports; third-party
    and stdlib imports are not followed (their AI-import risk is covered by the
    direct forbidden-list match, not by recursion into their source).
    """
    prefix = package_name + "."
    if not dotted.startswith(prefix):
        return None
    sub = dotted[len(prefix):].replace(".", "/")
    candidate = package_root / (sub + ".py")
    if candidate.is_file():
        return candidate
    pkg_init = package_root / sub / "__init__.py"
    if pkg_init.is_file():
        return pkg_init
    return None


def _resolve_relative(ref: _ImportRef, importer: Path, package_root: Path) -> list[Path]:
    """Resolve a relative import to the local .py file(s) it could reach.

    ``from .helper import x`` in studio.py resolves to ``helper.py``; ``from . import
    sub`` resolves to ``sub.py`` or ``sub/__init__.py``. A level of N walks N
    directories up from the importer's package. Returns only paths that exist on
    disk and stay inside ``package_root`` (a relative import can never escape it).
    """
    importer = importer.resolve()
    package_root = package_root.resolve()
    # base package dir of the importer (its own dir; a package __init__ stays put)
    base = importer.parent
    for _ in range(ref.relative_level - 1):
        base = base.parent

    targets: list[Path] = []

    def _candidates(stem_dir: Path) -> list[Path]:
        return [stem_dir.with_suffix(".py"), stem_dir / "__init__.py"]

    if ref.relative_module:
        stem = base / ref.relative_module.replace(".", "/")
        targets.extend(_candidates(stem))
        # also pull each imported name as a possible submodule under that package
        for name in ref.relative_names:
            targets.extend(_candidates(stem / name))
    else:
        # `from . import a, b` — each name is a sibling module/package
        for name in ref.relative_names:
            targets.extend(_candidates(base / name))

    out: list[Path] = []
    for cand in targets:
        try:
            cand_res = cand.resolve()
        except OSError:
            continue
        if cand_res.is_file() and _within(cand_res, package_root):
            out.append(cand_res)
    return out


def _within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


# ─── The scan ──────────────────────────────────────────────────────────────────


def scan_zone(
    package_root: Path | None = None,
    z0_modules: tuple[str, ...] = Z0_MODULES,
    forbidden: frozenset[str] = FORBIDDEN_AI_MODULES,
) -> ScanResult:
    """Scan every declared Z0 module (and the first-party modules they reach) for
    forbidden AI-client imports.

    Returns a :class:`ScanResult`. ``result.clean`` is True iff no offense was
    found. Each declared Z0 module is the root of a bounded transitive sweep that
    follows only first-party (in-package) imports, so an AI client smuggled into a
    helper that a Z0 module imports is still caught.
    """
    if package_root is None:
        package_root = Path(__file__).resolve().parents[1]  # app_studio/
    package_root = Path(package_root)
    package_name = package_root.name

    result = ScanResult(package_root=package_root)

    # Build the work set: each declared Z0 file, transitively expanded through
    # first-party imports. visited keeps the trail so transitive offenses can name
    # the Z0 entry point that reaches them.
    visited: dict[Path, str] = {}  # resolved path -> human "a.py -> b.py" trail

    def visit(path: Path, trail: str) -> None:
        rp = path.resolve()
        if rp in visited:
            return
        visited[rp] = trail
        tree = _parse(path)
        if tree is None:
            return
        for ref in _iter_imports(tree):
            if ref.absolute is not None:
                root = _forbidden_root(ref.absolute)
                if root is not None:
                    result.offenses.append(
                        Offense(
                            module_rel=_trail_head(trail),
                            lineno=ref.lineno,
                            imported=ref.absolute,
                            forbidden_root=root,
                            via=(trail if " -> " in trail else ""),
                        )
                    )
                    continue
                local = _local_import_target(ref.absolute, package_root, package_name)
                if local is not None and local.resolve() not in visited:
                    visit(local, f"{trail} -> {_rel(local, package_root)}")
            else:
                # relative import — internal only; follow each resolved local file
                for local in _resolve_relative(ref, path, package_root):
                    if local.resolve() not in visited:
                        visit(local, f"{trail} -> {_rel(local, package_root)}")

    for rel in z0_modules:
        path = package_root / rel
        if not path.is_file():
            result.missing.append(rel)
            continue
        result.scanned.append(rel)
        visit(path, rel)

    # Stable ordering for deterministic output (Z0 itself must be deterministic).
    result.offenses.sort(key=lambda o: (o.module_rel, o.lineno, o.imported))
    result.scanned.sort()
    result.missing.sort()
    return result


def _rel(path: Path, package_root: Path) -> str:
    try:
        return path.resolve().relative_to(package_root.resolve()).as_posix()
    except ValueError:
        return path.name


def _trail_head(trail: str) -> str:
    return trail.split(" -> ", 1)[0]


# ─── Reporting / entrypoint ────────────────────────────────────────────────────


def format_report(result: ScanResult) -> str:
    lines: list[str] = []
    lines.append("Z0 no-AI-in-deterministic-zone lint (boundary invariant B1)")
    lines.append(f"  package root : {result.package_root}")
    lines.append(f"  Z0 scanned   : {len(result.scanned)} module(s)")
    if result.missing:
        lines.append(
            f"  declared-but-absent (skipped): {', '.join(result.missing)}"
        )
    if result.clean:
        lines.append("  RESULT: PASS — no forbidden AI-client import in any Z0 module.")
        return "\n".join(lines)

    lines.append(
        f"  RESULT: FAIL — {len(result.offenses)} forbidden AI-client import(s) "
        f"in the deterministic zone:"
    )
    for off in result.offenses:
        where = f"{off.module_rel}:{off.lineno}"
        detail = f"imports `{off.imported}` (forbidden: {off.forbidden_root})"
        if off.via:
            lines.append(f"    - {where}  {detail}   [reached via {off.via}]")
        else:
            lines.append(f"    - {where}  {detail}")
    lines.append("")
    lines.append(
        "  An AI client may not appear in Z0 (generator/control/verification). "
        "See docs/iqrsqpi/02-spec/02-det-prob-boundary.md §0–§1, §10 (B1)."
    )
    return "\n".join(lines)


def run(package_root: Path | None = None) -> int:
    """Run the lint and return a process exit code: 0 = clean, 1 = offenders found."""
    result = scan_zone(package_root)
    print(format_report(result))
    return 0 if result.clean else 1


if __name__ == "__main__":
    sys.exit(run())
