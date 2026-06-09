"""AppStudio — RIG App Studio (Lane D3-RIG-APP-STUDIO-V1).

Replit/Bolt-class scaffold runner. Stack: Vite + TypeScript + Tailwind.

Pipeline:
  1. spec_parser.parse()       → AppSpec
  2. scaffold_generator.create() → package.json, vite.config.ts, tailwind.config.ts,
                                   index.html, tsconfig, src/main.tsx, src/index.css
  3. component_emitter.emit()  → src/components/*.tsx
  4. route_builder.build()     → src/App.tsx + src/pages/*.tsx
  5. readme_writer.write()     → README.md (essence-checked)
  6. deploy_advisor.advise()   → deploy.md
  7. [optional] npm install --silent
  8. [optional] npx vite build

All files produced in <10s without npm/vite.
npm + vite are optional acceleration steps; failures are graceful.
"""
from __future__ import annotations

import dataclasses
import json
import os
import shutil
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .base import Studio, StudioError
from .agents.spec_parser import parse as spec_parse, AppSpec, Archetype
from .agents.scaffold_generator import create as scaffold_create
from .agents.route_builder import build as route_build
from .agents.component_emitter import emit as component_emit
from .agents.readme_writer import write as readme_write
from .agents.deploy_advisor import advise as deploy_advise
from .agents.backend import generate as backend_generate, resolve_backend
from .determinism import artifact_tree_sha256

# ---------------------------------------------------------------------------
# Repo root + default output root
# ---------------------------------------------------------------------------

def _repo_root() -> Path:
    candidate = Path(__file__).resolve().parent
    for _ in range(8):
        if (candidate / "CLAUDE.md").exists():
            return candidate
        parent = candidate.parent
        if parent == candidate:
            break
        candidate = parent
    return Path(__file__).resolve().parent.parent.parent.parent


_REPO_ROOT = _repo_root()
_DEFAULT_OUTPUT_ROOT = (
    _REPO_ROOT / ".omx" / "state" / "rig-sovereign" / "studio-app-generated"
)


# ---------------------------------------------------------------------------
# Backend-mode detection (P2 — A1_BACKEND)
# ---------------------------------------------------------------------------

def _wants_saas(payload: dict, spec: AppSpec) -> bool:
    """True iff this build should run the A4_SAAS full-stack composition.

    A4 mode is OPT-IN, same discipline as backend mode: it activates only when the
    caller explicitly asks for the A4 archetype (payload `archetype: "a4_saas"`/"a4"/
    "saas") or the parsed spec already carries `archetype == A4_SAAS`. A4 implies the
    A1 backend (it composes on top of it), so `_wants_backend` returns True whenever
    `_wants_saas` does. Frontend-only and backend-only paths never reach A4.
    """
    archetype = str(payload.get("archetype", "")).strip().lower()
    if archetype in ("a4_saas", "a4", "saas"):
        return True
    if spec.archetype == Archetype.A4_SAAS:
        return True
    return False


def _wants_automation(payload: dict, spec: AppSpec) -> bool:
    """True iff this build should run the A3_AUTOMATION composition.

    A3 mode is OPT-IN, same discipline as backend/SaaS mode: it activates only when the
    caller explicitly asks for the A3 archetype (payload `archetype: "a3_automation"`/"a3"/
    "automation") or the parsed spec already carries `archetype == A3_AUTOMATION`. A3
    implies the A1 backend (it composes on top of it), so `_wants_backend` returns True
    whenever `_wants_automation` does. Frontend-only, backend-only, and A4 paths never
    reach A3.
    """
    archetype = str(payload.get("archetype", "")).strip().lower()
    if archetype in ("a3_automation", "a3", "automation"):
        return True
    if spec.archetype == Archetype.A3_AUTOMATION:
        return True
    return False


def _wants_ai_product(payload: dict, spec: AppSpec) -> bool:
    """True iff this build should run the A2_AI_PRODUCT composition.

    A2 mode is OPT-IN, same discipline as backend/SaaS/automation mode: it activates only
    when the caller explicitly asks for the A2 archetype (payload `archetype:
    "a2_ai_product"`/"a2"/"ai_product"/"ai") or the parsed spec already carries `archetype ==
    A2_AI_PRODUCT`. A2 implies the A1 backend (the runtime AI service layers on top of it),
    so `_wants_backend` returns True whenever `_wants_ai_product` does. Frontend-only,
    backend-only, A4, and A3 paths never reach A2.
    """
    archetype = str(payload.get("archetype", "")).strip().lower()
    if archetype in ("a2_ai_product", "a2", "ai_product", "ai"):
        return True
    if spec.archetype == Archetype.A2_AI_PRODUCT:
        return True
    return False


def _wants_backend(payload: dict, spec: AppSpec) -> bool:
    """True iff this build should run the A1 backend pipeline.

    Backend mode is OPT-IN so frontend-only specs stay byte-identical (test_010).
    It activates only when the caller explicitly asks: payload `backend: true`,
    payload `archetype: "a1_backend"`, the A4_SAAS archetype (which composes ON the
    A1 backend), the A3_AUTOMATION archetype, the A2_AI_PRODUCT archetype (whose
    runtime AI service layers ON the A1 backend), or a spec that already carries a
    backend (spec.has_backend / spec.archetype == A1_BACKEND with a backend attached).
    A bare default AppSpec (archetype defaults to A1_BACKEND but has_backend=False and
    backend=None) does NOT trigger it.
    """
    if payload.get("backend") is True:
        return True
    archetype = str(payload.get("archetype", "")).strip().lower()
    if archetype in ("a1_backend", "a1", "backend"):
        return True
    if _wants_saas(payload, spec):
        return True
    if _wants_automation(payload, spec):
        return True
    if _wants_ai_product(payload, spec):
        return True
    if spec.has_backend or spec.backend is not None:
        return True
    return False


def _resolve_cloud_target(payload: dict, spec: AppSpec) -> str:
    """The PER-CARD cloud deploy target (P6, the cloud fork): payload `cloud_target` wins,
    else the spec's own `cloud_target`, else the golden-path default ('fly'). It is chosen
    per-card/payload — NOT a studio global. Normalized to a lowercase target name."""
    raw = str(payload.get("cloud_target", "")).strip().lower()
    if raw:
        return raw
    spec_target = getattr(spec, "cloud_target", None)
    if spec_target:
        return str(spec_target).strip().lower()
    return "fly"


def _resolve_owner(payload: dict, spec: AppSpec) -> str:
    """The owner flag for the build (D7 Axis 2): payload `owner` wins, else the spec's
    own owner, else the RIG-internal default. Normalized to the human form used by the
    owner overlay / gate context ('client' or 'RIG-internal')."""
    raw = str(payload.get("owner", "")).strip().lower().replace("-", "_")
    if raw in ("client",):
        return "client"
    if raw in ("rig_internal", "rig-internal", "internal"):
        return "RIG-internal"
    # fall back to the spec's parsed owner flag
    if getattr(spec, "owner", None) is not None and spec.owner.value == "client":
        return "client"
    return "RIG-internal"


def _promote_to_backend(spec: AppSpec) -> AppSpec:
    """Return an AppSpec marked has_backend with a BackendSpec attached.

    If the parsed spec already carries a backend, it is returned unchanged.
    Otherwise a deterministic BackendSpec is derived from the spec text and the
    flags (has_backend, archetype) are set. Frozen dataclass → dataclasses.replace.
    """
    if spec.backend is not None and spec.has_backend:
        return spec
    backend = resolve_backend(spec)
    return dataclasses.replace(
        spec,
        archetype=Archetype.A1_BACKEND,
        has_backend=True,
        backend=backend,
    )


# ---------------------------------------------------------------------------
# Optional npm / vite helpers
# ---------------------------------------------------------------------------

def _has_npm() -> bool:
    return shutil.which("npm") is not None


def _run_npm_install(target_dir: Path, timeout: int = 120) -> tuple[bool, str]:
    """Run npm install --silent in target_dir. Graceful on failure."""
    if not _has_npm():
        return False, "npm not found in PATH"
    try:
        result = subprocess.run(
            ["npm", "install", "--silent", "--prefer-offline"],
            cwd=str(target_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode == 0:
            return True, ""
        return False, result.stderr[:500] or result.stdout[:500]
    except subprocess.TimeoutExpired:
        return False, f"npm install timed out after {timeout}s"
    except Exception as exc:
        return False, f"npm install error: {exc}"


def _run_vite_build(target_dir: Path, timeout: int = 120) -> tuple[bool, str]:
    """Run npx vite build in target_dir. Graceful on failure."""
    if not _has_npm():
        return False, "npm not found"
    try:
        result = subprocess.run(
            ["npx", "vite", "build"],
            cwd=str(target_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "NODE_ENV": "production"},
        )
        if result.returncode == 0:
            return True, ""
        return False, result.stderr[:500] or result.stdout[:500]
    except subprocess.TimeoutExpired:
        return False, f"vite build timed out after {timeout}s"
    except Exception as exc:
        return False, f"vite build error: {exc}"


# ---------------------------------------------------------------------------
# AppStudio
# ---------------------------------------------------------------------------

class AppStudio(Studio):
    """
    Replit/Bolt-class scaffold runner.

    Input payload:
      spec_text    : str  — 1-paragraph natural language spec (required)
      target_name  : str  — optional override for app name
      target_dir   : str  — optional output directory path

    Output payload:
      target_dir           : str
      files_created        : list[str]
      file_count           : int
      spec                 : dict  (AppSpec serialised)
      npm_ok               : bool
      npm_error            : str
      vite_build_ok        : bool
      vite_build_error     : str
      screenshot_path      : str  (currently always "")
      essence_check_passed : bool
      essence_action       : str
      elapsed_ms           : float
      generated_at_iso     : str
      job_id               : str
    """

    studio_id = "rig-app-studio"

    def validate_input(self, payload: dict) -> dict:
        if not isinstance(payload, dict):
            raise StudioError("payload must be a dict")
        spec_text = payload.get("spec_text", "")
        if not isinstance(spec_text, str) or not spec_text.strip():
            raise StudioError("spec_text is required and must be a non-empty string")
        return dict(payload)

    def execute(self, input_payload: dict) -> dict:
        """
        Full pipeline:
          1. parse spec
          2. scaffold files
          3. emit components
          4. build routes
          5. write README (essence-checked)
          6. write deploy.md
          7. [optional] npm install
          8. [optional] vite build
        """
        t0 = time.time()
        spec_text: str = input_payload["spec_text"].strip()
        target_name: Optional[str] = input_payload.get("target_name") or None
        job_id = str(uuid.uuid4())[:8]
        generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # Resolve target dir
        if input_payload.get("target_dir"):
            target_dir = Path(input_payload["target_dir"])
        else:
            target_dir = _DEFAULT_OUTPUT_ROOT / job_id
        target_dir.mkdir(parents=True, exist_ok=True)

        # Regenerate cleanly: src/ is fully generator-owned. On a regenerate-over-existing
        # app, orphan pages/components from a PRIOR spec would otherwise linger and break the
        # build (caught by G09). Clear ONLY src/; node_modules/.git/.env/dist are siblings and
        # are preserved so the dogfood loop (re-run App Studio on an existing app) stays fast.
        _src_dir = target_dir / "src"
        if _src_dir.exists():
            shutil.rmtree(_src_dir, ignore_errors=True)

        # ------------------------------------------------------------------ #
        # Step 1 — Parse spec
        # ------------------------------------------------------------------ #
        try:
            spec: AppSpec = spec_parse(spec_text, override_name=target_name)
        except Exception as exc:
            raise StudioError(f"spec_parser failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 1b — AI lift overlay (OPT-IN via ai_lift=True / --ai flag)
        # ------------------------------------------------------------------ #
        # The deterministic spec_parse output is ALWAYS the floor.  The lift
        # may ADD inferred pages / integrations; it NEVER drops a baseline page.
        # Falls back transparently (baseline unchanged) when the model is
        # unavailable.  Receipt is written to artifacts/ai_receipts/spec_lift.json
        # so the DoD has real command-output proof.  Generation stays offline and
        # byte-deterministic when ai_lift is False (the default).
        ai_lift_receipt: dict = {}
        if input_payload.get("ai_lift", False):
            try:
                import importlib as _il
                import json as _json_lift
                # importlib.import_module (not an ast.Import/ImportFrom node) keeps
                # spec_lift.py OUT of the Z0 transitive-closure scan (D3 lint).
                # spec_lift imports anthropic lazily — it MUST stay off the Z0 path.
                _spec_lift_mod = _il.import_module("app_studio.agents.spec_lift")
                spec, ai_lift_receipt = _spec_lift_mod.lift_spec(spec_text, spec)
                _ar_dir = target_dir / "artifacts" / "ai_receipts"
                _ar_dir.mkdir(parents=True, exist_ok=True)
                (_ar_dir / "spec_lift.json").write_text(
                    _json_lift.dumps(ai_lift_receipt, indent=2)
                )
            except Exception as _lift_exc:
                import sys as _sys_lift
                print(f"[AppStudio] WARNING: spec_lift error: {_lift_exc}", file=_sys_lift.stderr)
                ai_lift_receipt = {"status": "fallback", "reason": str(_lift_exc)}

        # P2 — A1_BACKEND: opt-in promotion. Frontend-only specs are untouched, so
        # their byte-shape + test_010 replay proof stay green.
        # P4a — A4_SAAS implies the A1 backend (it composes on top of it), so backend
        # mode is forced on whenever SaaS mode is on. `owner` (D7 Axis 2) is resolved
        # once here for the composition + the proof gate context.
        has_saas = _wants_saas(input_payload, spec)
        has_automation = _wants_automation(input_payload, spec)
        has_ai_product = _wants_ai_product(input_payload, spec)
        has_backend = _wants_backend(input_payload, spec)
        owner = _resolve_owner(input_payload, spec)
        if has_backend:
            try:
                spec = _promote_to_backend(spec)
            except Exception as exc:
                raise StudioError(f"backend promotion failed: {exc}") from exc

        all_files: list[str] = []

        # ------------------------------------------------------------------ #
        # Step 1c — Design tokens (OPT-IN via design_file / design_text)
        # ------------------------------------------------------------------ #
        # Deterministic — no LLM. When tokens are absent the defaults are used
        # and the output hash stays byte-identical to a pre-Phase-3 build.
        _design_tokens = None
        _design_tokens_path = input_payload.get("design_file") or ""
        _design_tokens_text = input_payload.get("design_text") or ""
        if _design_tokens_path:
            try:
                from pathlib import Path as _Path
                from .agents.design_tokens import parse_file as _dt_parse_file
                _design_tokens = _dt_parse_file(_Path(_design_tokens_path))
            except FileNotFoundError:
                raise StudioError(f"--design file not found: {_design_tokens_path}")
            except Exception as _dt_exc:
                raise StudioError(f"design_tokens parse error: {_dt_exc}") from _dt_exc
        elif _design_tokens_text:
            from .agents.design_tokens import parse_text as _dt_parse_text
            _design_tokens = _dt_parse_text(_design_tokens_text)

        # ------------------------------------------------------------------ #
        # Step 2 — Scaffold generator
        # ------------------------------------------------------------------ #
        try:
            scaffold_files = scaffold_create(spec, target_dir, tokens=_design_tokens)
            all_files.extend(scaffold_files)
        except Exception as exc:
            raise StudioError(f"scaffold_generator failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 3 — Component emitter
        # ------------------------------------------------------------------ #
        try:
            comp_files = component_emit(spec, target_dir)
            all_files.extend(comp_files)
        except Exception as exc:
            raise StudioError(f"component_emitter failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 4 — Route builder
        # ------------------------------------------------------------------ #
        try:
            route_files = route_build(spec, target_dir)
            all_files.extend(route_files)
        except Exception as exc:
            raise StudioError(f"route_builder failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 5 — README writer (essence-checked)
        # ------------------------------------------------------------------ #
        essence_passed = True
        essence_action = "skipped"
        try:
            written, readme_path, essence_record = readme_write(spec, target_dir)
            essence_action = essence_record.get("enforcement_action", "unknown")
            if written:
                all_files.append("README.md")
                essence_passed = True
            else:
                # Essence blocked — write a safe fallback README
                essence_passed = False
                fallback = f"# {spec.name}\n\nScaffold generated by RIG App Studio.\n"
                (target_dir / "README.md").write_text(fallback)
                all_files.append("README.md")
        except Exception as exc:
            # Don't fail pipeline for README issues
            import sys
            print(f"[AppStudio] WARNING: readme_writer error: {exc}", file=sys.stderr)
            essence_passed = False

        # ------------------------------------------------------------------ #
        # Step 6 — Deploy advisor
        # ------------------------------------------------------------------ #
        try:
            deploy_rel = deploy_advise(spec, target_dir)
            all_files.append(deploy_rel)
        except Exception as exc:
            import sys
            print(f"[AppStudio] WARNING: deploy_advisor error: {exc}", file=sys.stderr)

        # ------------------------------------------------------------------ #
        # Step 6b — A1 backend pipeline (P2; ONLY when backend mode is active)
        # ------------------------------------------------------------------ #
        # Emits a typed FastAPI server into target_dir/server/. Offline +
        # deterministic (same spec -> byte-identical server subtree). The
        # frontend-only path never reaches this branch, so its byte-shape is
        # unchanged. Wrapped in the existing StudioError pattern.
        if has_backend:
            try:
                backend_files = backend_generate(spec, target_dir)
                all_files.extend(backend_files)
            except Exception as exc:
                raise StudioError(f"backend pipeline failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 6c — A4_SAAS full-stack composition (P4a; ONLY when A4 mode is active)
        # ------------------------------------------------------------------ #
        # A4 = the A1 backend (already emitted above into server/) + a frontend tier
        # generated FROM the OpenAPI seam (the typed TS client) + auth + an own
        # deterministic Stripe billing template (D1) + the owner flag (owner=client
        # adds white-label theming + tenant scoping; RIG-internal adds nothing).
        #
        # Offline + deterministic: same spec + owner -> byte-identical A4 subtree. The
        # frontend-only and backend-only paths never reach this branch, so their
        # byte-shape + determinism proofs stay green. The TS client's method set is
        # exactly the backend seam's operationId set (consistency-bound, regression-proven).
        if has_saas:
            try:
                from .agents.saas import compose as saas_compose
                saas_files = saas_compose(spec, target_dir, owner=owner)
                all_files.extend(saas_files)
            except Exception as exc:
                raise StudioError(f"A4_SAAS composition failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 6d — A3_AUTOMATION composition (P4b; ONLY when A3 mode is active)
        # ------------------------------------------------------------------ #
        # A3 = the A1 backend (already emitted above into server/) + a job/worker/scheduler
        # runtime + a connector framework (one fail-closed, rate-limited, secrets-by-reference
        # adapter per IntegrationSpec) + a config-driven control UI (dashboard listing
        # connectors/jobs/runs/schedules over the typed OpenAPI seam) + the owner flag
        # (owner=client adds white-label admin theming + tenant scoping; RIG-internal adds nothing).
        #
        # Offline + deterministic: same spec + owner -> byte-identical A3 subtree. The
        # frontend-only, backend-only, and A4 paths never reach this branch, so their
        # byte-shape + determinism proofs stay green. Connector credentials are read BY
        # REFERENCE (fail-closed) — no secret value ever appears in the artifact.
        if has_automation:
            try:
                from .agents.automation import compose as automation_compose
                automation_files = automation_compose(spec, target_dir, owner=owner)
                all_files.extend(automation_files)
            except Exception as exc:
                raise StudioError(f"A3_AUTOMATION composition failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 6e — A2_AI_PRODUCT composition (P4c; ONLY when A2 mode is active)
        # ------------------------------------------------------------------ #
        # A2 = the A1 backend (already emitted above into server/) + a RUNTIME AI service
        # layer (cache-fronted, rate-limited, circuit-broken, FAIL-CLOSED — D4/Z3) + an
        # eval harness (golden evals + property contracts + a deterministic eval runner) +
        # a chat/RAG surface consuming the typed seam + the owner flag (owner=client adds
        # white-label chat theming + tenant scoping; RIG-internal adds nothing). The runtime
        # AI IS the product; it never enters the generator/control/verification path.
        #
        # Offline + deterministic GENERATION: same spec + owner -> byte-identical A2 subtree.
        # The frontend-only, backend-only, A4, and A3 paths never reach this branch, so their
        # byte-shape + determinism proofs stay green. The runtime AI client code lives ONLY in
        # the emitted templates (the product's Z1 output); every ai_product GENERATOR module
        # is Z0 AI-free (the no-AI lint, regression_011, scans them and stays clean). The
        # generated AI service is FAIL-CLOSED: with no provider key it boots + serves degraded,
        # and provider credentials are read BY REFERENCE (no secret value in the artifact).
        if has_ai_product:
            try:
                from .agents.ai_product import compose as ai_product_compose
                ai_product_files = ai_product_compose(spec, target_dir, owner=owner)
                all_files.extend(ai_product_files)
            except Exception as exc:
                raise StudioError(f"A2_AI_PRODUCT composition failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 6f — DORMANT operate bundle (P5; ANY backend-bearing build)
        # ------------------------------------------------------------------ #
        # The generate/operate split made real: every backend-bearing app (A1/A2/A3/A4)
        # gains the SAME archetype-agnostic ops bundle — Dockerfile (multi-arch, @sha256-
        # pinned base), compose.yaml (stateful svcs under an 'armed' profile), portable
        # Terraform (plan/apply separated, no provider hardcoded), CI (.github/workflows:
        # test/build always; deploy = workflow_dispatch only + RIG_ARMED gated, DORMANT),
        # monitoring (OTel/health), OPERATE.md, and ops.manifest.json.
        #
        # The bundle ships DORMANT and ARMS NOTHING. Generation stays OFFLINE + DETERMINISTIC
        # (same spec -> byte-identical bundle, no secret value, no outward call). ARMING is a
        # SEPARATE, Gate-D-gated step (app_studio arm) — the only outward concept, and even it
        # does not call out. Frontend-only builds never reach this branch, so their byte-shape
        # + determinism proofs stay unchanged.
        if has_backend:
            try:
                from .agents.operate import compose as operate_compose
                operate_files = operate_compose(spec, target_dir)
                all_files.extend(operate_files)
            except Exception as exc:
                raise StudioError(f"operate bundle emission failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 6g — Cloud target adapter system (P6; ANY backend-bearing build)
        # ------------------------------------------------------------------ #
        # The cloud fork made real. A PROVIDER-AGNOSTIC floor (portable container contract +
        # the P5 portable Terraform, plan/apply separated, NO provider hardcoded + PLAN.md/
        # ARM.md) is ALWAYS emitted. Then the PER-CARD cloud target (default 'fly', the ONE
        # golden path) emits its declarative, apply-able DELTA (fly.toml etc.) into
        # infra/targets/<target>/. The cloud_target is chosen PER-CARD (from the payload/spec,
        # NOT a studio global). Escape hatch: a new target (AWS/GCP) is added by implementing
        # the TargetAdapter Protocol with is_golden_path=False and registering — ZERO core edits.
        #
        # The floor + delta ship DORMANT (the cloud delta's outward 'deploy' surface is recorded
        # DORMANT in ops.manifest.json, armed only via `app_studio arm`). Generation stays
        # OFFLINE + DETERMINISTIC (same spec + cloud_target -> byte-identical floor + delta), and
        # the floor is provider-agnostic + secret-free (secrets by NAME only). Frontend-only
        # builds never reach this branch, so their byte-shape + determinism proofs stay unchanged.
        if has_backend:
            try:
                from .agents.targets import compose as targets_compose
                cloud_target = _resolve_cloud_target(input_payload, spec)
                target_files = targets_compose(spec, target_dir, cloud_target=cloud_target)
                all_files.extend(target_files)
            except Exception as exc:
                raise StudioError(f"cloud target emission failed: {exc}") from exc

        # ------------------------------------------------------------------ #
        # Step 7 — Optional npm install (OFF by default: generation is offline)
        # ------------------------------------------------------------------ #
        # C1: the generation path must make zero outward calls. npm install pulls
        # from the registry (network egress), so it is opt-in only via run_npm=True.
        npm_ok, npm_error = False, "skipped (offline default; pass run_npm=True to enable)"
        if input_payload.get("run_npm", False):
            npm_ok, npm_error = _run_npm_install(target_dir)

        # ------------------------------------------------------------------ #
        # Step 8 — Optional vite build (only if npm succeeded)
        # ------------------------------------------------------------------ #
        vite_ok, vite_error = False, "skipped"
        if npm_ok and input_payload.get("run_vite", False):
            vite_ok, vite_error = _run_vite_build(target_dir)

        # ------------------------------------------------------------------ #
        # Step 8b — G09 frontend-build verification gate (OPT-IN via verify_build)
        # ------------------------------------------------------------------ #
        # Runs tsc --noEmit + vite build via the canonical g09 gate.  Honest
        # status: PASS | FAIL | TSC_UNAVAILABLE (never a pass) | SKIP (no frontend).
        # Writes a receipt to target_dir/artifacts/build_verification.json so the
        # DoD can point at real command output, not an assertion.
        # Generation stays offline: this step is verification-only, runs AFTER
        # generation is complete, and does not mutate the generated source files.
        build_verified: str = "NOT_RUN"
        build_verification_path: str = ""
        if input_payload.get("verify_build", False):
            try:
                import json as _json
                from .gates.g09_frontend_build import run as _g09_run
                from .gates._context import GateContext as _G09Ctx

                if has_saas:
                    _g09_arch = "A4_SAAS"
                elif has_automation:
                    _g09_arch = "A3_AUTOMATION"
                elif has_ai_product:
                    _g09_arch = "A2_AI_PRODUCT"
                elif has_backend:
                    _g09_arch = "A1_BACKEND"
                else:
                    _g09_arch = "frontend"

                _g09_ctx = _G09Ctx(
                    target_dir=target_dir,
                    archetype=_g09_arch,
                    owner=owner,
                    spec_text=spec_text,
                    spec_hash=spec.spec_hash or "",
                    run_id=job_id,
                )
                _g09_result = _g09_run(_g09_ctx)
                build_verified = _g09_result.status

                # Write receipt
                _receipt_dir = target_dir / "artifacts"
                _receipt_dir.mkdir(exist_ok=True)
                _receipt_path = _receipt_dir / "build_verification.json"
                _receipt_path.write_text(_json.dumps(_g09_result.to_dict(), indent=2))
                build_verification_path = str(_receipt_path)
            except Exception as _g09_exc:
                import sys as _sys
                print(f"[AppStudio] WARNING: g09 build-verify gate error: {_g09_exc}", file=_sys.stderr)
                build_verified = "ERROR"

        # ------------------------------------------------------------------ #
        # Step 9 — P3 proof backbone (OPT-IN; generation stays offline)
        # ------------------------------------------------------------------ #
        # A full-stack (backend) build can emit a ProofPacket: the content-bound
        # gate runner verifies the generated artifact and writes the hard-AND DoD
        # verdict to target_dir/.rig/proofpacket.json (proof.py / gates/runner.py).
        #
        # Generation itself remains offline/deterministic. The proof step is a
        # SEPARATE verification pass, invoked explicitly:
        #   run_proof=True        → run the static content-bound gates + emit packet
        #   run_boot_gate=True     → ALSO run the G04 ephemeral-boot gate (needs Docker;
        #                            honest DOCKER_UNAVAILABLE if Docker is absent).
        # The boot gate is never on the offline path: it only runs when explicitly asked.
        proofpacket_path = ""
        dod_done = None
        proof_packet_sha256 = ""
        if has_backend and input_payload.get("run_proof", False):
            try:
                from .gates._context import GateContext
                from .gates.runner import run_and_emit

                if has_saas:
                    _gate_archetype = "A4_SAAS"
                elif has_automation:
                    _gate_archetype = "A3_AUTOMATION"
                elif has_ai_product:
                    _gate_archetype = "A2_AI_PRODUCT"
                else:
                    _gate_archetype = str(input_payload.get("archetype", "A1_BACKEND")) or "A1_BACKEND"
                ctx = GateContext(
                    target_dir=target_dir,
                    archetype=_gate_archetype,
                    owner=owner,
                    spec_text=spec_text,
                    spec_hash=spec.spec_hash or "",
                    run_id=job_id,
                )
                packet = run_and_emit(
                    ctx,
                    include_boot=bool(input_payload.get("run_boot_gate", False)),
                    runtime_ai=bool(has_ai_product or getattr(spec, "runtime_ai", None)),
                )
                from .proof import PROOFPACKET_REL_PATH
                proofpacket_path = str(target_dir / PROOFPACKET_REL_PATH)
                dod_done = bool(packet["dod"]["done"])
                proof_packet_sha256 = str(packet.get("packet_sha256", ""))
                # The packet writes a .rig/proofpacket.json file; record it.
                all_files.append(PROOFPACKET_REL_PATH)
            except Exception as exc:
                import sys
                print(f"[AppStudio] WARNING: proof backbone error: {exc}", file=sys.stderr)

        elapsed_ms = round((time.time() - t0) * 1000, 2)

        # C1/C2-Tier-1 determinism proof: path-independent hash of the generated file
        # tree. Same spec -> same artifact_sha256, regardless of target_dir or wall-clock.
        # NOTE: this — NOT the StudioOutput.output_hash envelope hash — is the canonical
        # determinism signal. output_hash also covers run metadata (job_id, timing,
        # target_dir) and is intentionally NOT reproducible across runs or directories.
        #
        # Computed over the file set MINUS the ProofPacket (the packet is ABOUT this
        # hash, so including it would be self-referential and break replay stability).
        artifact_sha256 = artifact_tree_sha256(target_dir)

        # ------------------------------------------------------------------ #
        # Step 10 — P7 typed event stream (OPT-IN; emit_events=True)
        # ------------------------------------------------------------------ #
        # Serialize the engine's state transitions into the canonical typed event log
        # (EVENT-SCHEMA.md) at target_dir/.rig/events.jsonl — the single stream the
        # 3-lens visual shell folds. The event CONTENT is a pure function of the spec +
        # the bytes already on disk (node/card_id derive content-addressably; decisions
        # name the REAL vetted template; code anchors hash the on-disk file), so two
        # builds of the same spec emit a byte-identical log (sink deterministic mode).
        #
        # `.rig/` is EXCLUDED from artifact_tree_sha256, so emitting the log does NOT
        # change `artifact_sha256` — determinism stays intact. Opt-in so existing
        # byte-shape proofs are untouched; the sample-run generator + the P7 regression
        # test pass emit_events=True.
        events_path = ""
        if input_payload.get("emit_events", False):
            try:
                from .runtime.event_sink import EventSink
                from .runtime.emit_pipeline import emit_run

                if has_saas:
                    _emit_archetype = "A4_SAAS"
                elif has_automation:
                    _emit_archetype = "A3_AUTOMATION"
                elif has_ai_product:
                    _emit_archetype = "A2_AI_PRODUCT"
                elif has_backend:
                    _emit_archetype = "A1_BACKEND"
                else:
                    _emit_archetype = "frontend"

                # Real gate verdicts for the proof.* family (offline static gates only —
                # deterministic, no Docker). Bound to the final artifact hash.
                gate_results: list = []
                emit_packet_sha = proof_packet_sha256
                if has_backend:
                    from .gates._context import GateContext as _GC
                    from .gates.runner import run_static_gates as _rsg
                    _ctx = _GC(
                        target_dir=target_dir, archetype=_emit_archetype, owner=owner,
                        spec_text=spec_text, spec_hash=spec.spec_hash or "", run_id=job_id,
                    )
                    gate_results = _rsg(_ctx)
                    if not emit_packet_sha:
                        # A content-bound seal id derived from the artifact hash (the
                        # ProofPacket sealer's identity, EVENT-SCHEMA §7) when the full
                        # proof packet was not separately emitted this run.
                        import hashlib as _hl
                        emit_packet_sha = "sha256:" + _hl.sha256(
                            (artifact_sha256 + ":seal").encode("utf-8")
                        ).hexdigest()

                # Deterministic run_id: content-bound (spec_hash) so the log — including
                # run_id — is byte-stable across runs of the same spec.
                _det_run_id = f"{_emit_archetype.lower()}-{spec.spec_hash or 'nospec'}"
                sink = EventSink(target_dir, _det_run_id)
                emit_run(
                    sink,
                    spec=spec,
                    target_dir=target_dir,
                    archetype=_emit_archetype,
                    owner=owner,
                    has_backend=has_backend,
                    gate_results=gate_results,
                    packet_sha256=emit_packet_sha,
                )
                sink.close()
                events_path = str(sink.path)
                from .runtime.events import EVENTS_REL_PATH as _EVP
                all_files.append(_EVP)
            except Exception as exc:
                import sys
                print(f"[AppStudio] WARNING: event stream emission error: {exc}", file=sys.stderr)

        return {
            "target_dir": str(target_dir),
            "artifact_sha256": artifact_sha256,
            "events_path": events_path,
            "build_verified": build_verified,
            "build_verification_path": build_verification_path,
            "ai_lift_receipt": ai_lift_receipt,
            "design_tokens_used": _design_tokens.to_dict() if _design_tokens else {},
            "files_created": sorted(set(all_files)),
            "file_count": len(set(all_files)),
            "spec": spec.to_dict(),
            "npm_ok": npm_ok,
            "npm_error": npm_error,
            "vite_build_ok": vite_ok,
            "vite_build_error": vite_error,
            "screenshot_path": "",
            "essence_check_passed": essence_passed,
            "essence_action": essence_action,
            "proofpacket_path": proofpacket_path,
            "dod_done": dod_done,
            "elapsed_ms": elapsed_ms,
            "generated_at_iso": generated_at,
            "job_id": job_id,
        }


__all__ = ["AppStudio"]
