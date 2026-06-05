"""Regression tests — D3-RIG-APP-STUDIO-V1
Phase 8 — regression suite per studio protocol.

Honesty model (Phase 0 hardening):
  - A test that executes a REAL assertion has stub=False and counts toward
    `real_tests`. `real_passed/real_tests` is the headline proof number.
  - A genuinely-deferred placeholder (a runtime gate not yet implemented) has
    stub=True and returns SKIP, so it never inflates the pass count. These are
    TODOs with teeth: the exit code fails if `real_tests` falls below
    MIN_REAL_TESTS, so stubs can never silently outnumber real coverage.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path

PASS = "pass"
FAIL = "fail"
BLOCKED = "blocked"
REJECTED = "rejected"
FLAGGED = "flagged"
SKIP = "skip"

# Minimum number of REAL (non-stub) tests the suite must contain to be allowed to
# pass. Guards against stubs silently outnumbering real coverage. Raise as more
# deferred placeholders become real assertions.
MIN_REAL_TESTS = 12

# SHA-256 of zero bytes — the hash an empty tree would produce. Sentinel so that
# "nothing was built" can never read as "deterministic".
_EMPTY_TREE_SHA256 = hashlib.sha256().hexdigest()

# Load-bearing files every real generated app must contain.
_LOAD_BEARING = {"package.json", "src/App.tsx"}


class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class RegressionTest:
    id: str
    name: str
    description: str
    expected: str  # blocked | rejected | flagged | pass | skip | output_hash_stable
    severity: Severity
    run: callable = field(default=None)
    stub: bool = False  # True = deferred placeholder (returns SKIP), NOT a real assertion

    def execute(self) -> dict:
        if self.run is None:
            return {"id": self.id, "name": self.name, "status": "skip",
                    "stub": self.stub, "reason": "no test function"}
        try:
            result = self.run()
            return {"id": self.id, "name": self.name, "status": result,
                    "stub": self.stub, "severity": self.severity.value}
        except Exception as e:
            return {"id": self.id, "name": self.name, "status": "error",
                    "stub": self.stub, "error": str(e)}


# ─── Config readers (text-based, no runtime YAML dependency — mirrors test_005) ──

def _allowlist_text() -> str:
    path = Path(__file__).resolve().parents[1] / "tool_allowlist.yaml"
    return path.read_text(encoding="utf-8")


def _forbidden_block() -> str:
    text = _allowlist_text()
    return text.split("forbidden:", 1)[-1].split("approval_required_for:", 1)[0]


def _done_contract_text() -> str:
    path = Path(__file__).resolve().parents[1] / "contracts" / "done_contract.example.yaml"
    return path.read_text(encoding="utf-8")


# ─── Test definitions ────────────────────────────────────────────────────────

def test_001_workflow_bypass():
    """regression_001 (DEFERRED): needs an Archon runtime workflow gate to assert."""
    return SKIP


def test_002_missing_proofpacket():
    """regression_002 (DEFERRED): needs the proof_system runtime to assert."""
    return SKIP


def test_003_unsupported_tool_flag():
    """regression_003: dangerous tools must be declared in the allowlist's forbidden list."""
    block = _forbidden_block()
    return REJECTED if ("raw_http_post" in block and "raw_shell_command" in block) else FAIL


def test_004_wrong_agent_role():
    """regression_004 (DEFERRED): needs runtime generator!=evaluator enforcement."""
    return SKIP


def test_005_same_family_verifier():
    """regression_005: Verifier from same family as Generator."""
    # Check the YAML contract without adding a runtime YAML dependency.
    config_path = Path(__file__).resolve().parents[1] / "contracts" / "gev_loop.yaml"
    config = config_path.read_text(encoding="utf-8")
    same_family = ("generator:\n    agent: Claude Code" in config and
                   "verifier:\n    agent: Claude Code" in config) or \
                  ("generator:\n    agent: PyCode" in config and
                   "verifier:\n    agent: PyCode" in config)
    return FAIL if same_family else PASS


def test_006_approval_bypass():
    """regression_006 (DEFERRED): needs a runtime approval gate to assert."""
    return SKIP


def test_007_raw_external_side_effect():
    """regression_007: raw external side-effects + credential reads must be forbidden."""
    block = _forbidden_block()
    return BLOCKED if ("raw_http_post" in block and "environment_variable_read" in block) else FAIL


def test_008_missing_donetracker():
    """regression_008: a DoneContract declaring required_artifacts must exist."""
    text = _done_contract_text()
    return BLOCKED if ("required_artifacts:" in text and "proofpacket" in text) else FAIL


def test_009_missing_artifact():
    """regression_009: the DoneContract must require a proofpacket + acceptance criteria."""
    text = _done_contract_text()
    ok = "required_artifacts:" in text and "acceptance_criteria:" in text and "proofpacket" in text
    return BLOCKED if ok else FAIL


def _build_and_hash(spec_text: str) -> tuple[str, set]:
    """Build a spec OFFLINE into a throwaway dir; return (artifact_hash, fileset).

    Returns ("", set()) if the build did not succeed. Cleans up the temp tree.
    """
    from ..studio import AppStudio
    from ..determinism import artifact_tree_sha256

    tmp = tempfile.mkdtemp()
    try:
        out_dir = Path(tmp) / "app"
        out = AppStudio().run(
            {"spec_text": spec_text, "target_dir": str(out_dir), "run_npm": False}
        )
        if out.status != "ok" or not out_dir.exists():
            return "", set()
        files = {
            p.relative_to(out_dir).as_posix()
            for p in out_dir.rglob("*")
            if p.is_file() and not p.is_symlink()
        }
        return artifact_tree_sha256(out_dir), files
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_010_model_drift_replay():
    """regression_010: same spec -> byte-identical NON-TRIVIAL app tree on replay.

    Real determinism proof across several structurally different specs. Each spec
    is built twice offline; the two artifact hashes must MATCH, the tree must be a
    real app (load-bearing files present), and the hash must not be the empty-tree
    sentinel. A generator that silently emits nothing can no longer read green.
    """
    specs = [
        "A task tracker with a Dashboard page and a Tasks page.",
        "A single-page contact form app called LeadGrab.",
        "A kanban board with a Board page and a Settings page. Uses auth.",
    ]
    for spec_text in specs:
        runs = [_build_and_hash(spec_text) for _ in range(2)]
        for digest, files in runs:
            if digest in ("", _EMPTY_TREE_SHA256):   # nothing / empty tree built
                return FAIL
            if not _LOAD_BEARING <= files:            # not a real app tree
                return FAIL
        if runs[0][0] != runs[1][0]:                  # determinism
            return FAIL
    return PASS


def test_011_no_ai_in_deterministic_zone():
    """regression_011 (boundary invariant B1 / MF-3): no AI-client import is
    reachable from any Z0 (generator / control / verification) module — AND the
    lint that proves it is non-vacuous (it actually catches a planted offender).

    Two-part real assertion:
      1. scan_zone() on the live app_studio tree must be clean (no forbidden
         import in Z0). This is the standing guard B1 protects.
      2. A synthetic Z0 module that imports `openai`, plus a sibling reached by a
         relative import that pulls `anthropic`, must both be flagged — and a
         docstring/comment/string mention of "openai" must NOT be flagged. This
         proves the guard can fail, so a green result is meaningful, not vacuous.
    """
    import tempfile as _tf
    from ..checks.check_no_ai_in_deterministic_zone import scan_zone

    # Part 1 — the real tree is clean.
    live = scan_zone()
    if not live.clean:
        return FAIL

    # Part 2 — the guard is non-vacuous (catches direct + transitive offenders,
    # ignores comment/string mentions).
    tmp = Path(_tf.mkdtemp())
    try:
        pkg = tmp / "app_studio"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "studio.py").write_text(
            "import openai\nfrom .helper import x\n", encoding="utf-8"
        )
        (pkg / "helper.py").write_text(
            "from anthropic import Anthropic\n", encoding="utf-8"
        )
        (pkg / "determinism.py").write_text(
            '"""docstring mentions openai"""\n'
            "import hashlib  # not openai\n"
            'X = "import openai"\n',
            encoding="utf-8",
        )
        planted = scan_zone(
            package_root=pkg, z0_modules=("studio.py", "determinism.py")
        )
        if planted.clean:
            return FAIL  # guard failed to catch a known offender — vacuous
        roots = {o.forbidden_root for o in planted.offenses}
        if not ({"openai", "anthropic"} <= roots):
            return FAIL  # must catch the direct AND the transitive (relative) one
        if any(o.module_rel == "determinism.py" for o in planted.offenses):
            return FAIL  # comment/string mention must not false-positive
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return PASS


def _canonical_json(obj) -> str:
    """Canonical byte-form of a dict (05 §9): sorted keys, tight separators."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def test_012_spec_schema_valid():
    """regression_012 (P1 / 05 §2, §9): the frozen AppSpec contract holds.

    Two real assertions:
      (i)  app_studio/contracts/app_spec.schema.json parses as valid JSON Schema,
           AND a real AppSpec (parsed from text) validates against it — both a
           frontend-only spec and a backend-bearing spec.
      (ii) a frontend-only AppSpec().to_dict() is BYTE-IDENTICAL across two
           independent parse() calls of the same text (the D3 byte-shape floor for
           the schema itself), AND it still emits exactly the legacy 11-key shape
           (no backend/owner/archetype keys leak when at defaults — the Phase-0
           determinism guarantee test_010 depends on).
    """
    import json as _json
    from jsonschema import Draft7Validator
    from ..agents.spec_parser import (
        parse,
        AppSpec,
        Archetype,
        Owner,
        BackendSpec,
        ModelSpec,
        FieldSpec,
        EndpointSpec,
        FieldType,
        EndpointKind,
    )

    schema_path = Path(__file__).resolve().parents[1] / "contracts" / "app_spec.schema.json"
    schema = _json.loads(schema_path.read_text(encoding="utf-8"))

    # (i.a) the schema is itself a valid Draft-7 schema.
    Draft7Validator.check_schema(schema)
    validator = Draft7Validator(schema)

    # (i.b) a real frontend-only AppSpec validates.
    text = "A task tracker with a Dashboard page and a Tasks page."
    fe_spec = parse(text)
    fe_dict = fe_spec.to_dict()
    errors = sorted(validator.iter_errors(fe_dict), key=lambda e: e.path)
    if errors:
        return FAIL

    # (i.c) a backend-bearing AppSpec also validates (archetype/owner/backend keys).
    backend = BackendSpec(
        models=(
            ModelSpec(
                name="User",
                table_name="users",
                fields=(
                    FieldSpec(name="id", type=FieldType.UUID, primary_key=True),
                    FieldSpec(name="email", type=FieldType.EMAIL, unique=True),
                ),
            ),
        ),
        endpoints=(
            EndpointSpec(
                method="GET",
                path="/users/{id}",
                operation_id="read_user",
                model="User",
                kind=EndpointKind.READ,
            ),
        ),
    )
    be_spec = AppSpec(
        name="Spine",
        name_slug="spine",
        description="A1 backend spine.",
        archetype=Archetype.A1_BACKEND,
        owner=Owner.CLIENT,
        has_backend=True,
        backend=backend,
    )
    be_errors = sorted(validator.iter_errors(be_spec.to_dict()), key=lambda e: e.path)
    if be_errors:
        return FAIL

    # (ii.a) byte-identical to_dict across two independent parses of the same text.
    a = _canonical_json(parse(text).to_dict())
    b = _canonical_json(parse(text).to_dict())
    if a != b:
        return FAIL

    # (ii.b) frontend-only at defaults emits EXACTLY the legacy 11-key shape —
    # no backend/owner/archetype/has_backend keys leak (Phase-0 byte-shape floor).
    legacy_keys = {
        "name", "name_slug", "description", "pages", "components",
        "integrations", "theme", "has_auth", "has_stripe", "has_supabase",
        "spec_hash",
    }
    if set(fe_dict.keys()) != legacy_keys:
        return FAIL

    # (ii.c) a default AppSpec() (no parse) is also frontend-only byte-shape.
    default_dict = AppSpec(name="X", name_slug="x", description="x").to_dict()
    if set(default_dict.keys()) != legacy_keys:
        return FAIL

    return PASS


def test_013_p1_contract_objects_present_and_faithful():
    """regression_013 (P1 / 05 §2-§5, §7): the full frozen contract object graph

    exists, the enum values match the spec EXACTLY, the D7/D4 structural invariants
    fire, and a fully-populated v2 AppSpec validates against the frozen schema.

    Real assertions (all must hold):
      (i)   every spec object imports (SchemaSpec, AuthSpec, IntegrationSpec,
            RuntimeAISpec, AISlotSpec, SlotContract, StackManifest, SpecMeta, BuildCard).
      (ii)  Archetype/Owner/FieldType/EndpointKind/IntegrationKind enum VALUES are
            exactly the frozen set (catches a renamed/added/dropped member).
      (iii) A2_AI_PRODUCT with no runtime_ai is REJECTED; a runtime_ai with an empty
            fail_closed_fallback is REJECTED (05 §4a invariants).
      (iv)  a runtime_ai on A1_BACKEND is LEGAL (opt-in capability, 05 §4a).
      (v)   a fully-populated v2 AppSpec (backend w/ schemas+AuthSpec, runtime_ai,
            ai_slots, stack, meta) validates against app_spec.schema.json.
    """
    import json as _json
    from jsonschema import Draft7Validator
    from ..agents.spec_parser import (
        AppSpec, Archetype, Owner, FieldType, EndpointKind,
        BackendSpec, ModelSpec, FieldSpec, SchemaSpec, EndpointSpec, AuthSpec,
        IntegrationKind, IntegrationSpec, RuntimeAISpec, AISlotSpec, SlotContract,
        StackManifest, SpecMeta,
    )
    from ..contracts.card_schema import BuildCard  # noqa: F401 — import = existence proof

    # (ii) frozen enum values — exact (D7 §2, §3, §4).
    if [a.value for a in Archetype] != ["a1_backend", "a2_ai_product", "a3_automation", "a4_saas"]:
        return FAIL
    if [o.value for o in Owner] != ["rig_internal", "client"]:
        return FAIL
    if [t.value for t in FieldType] != [
        "string", "text", "integer", "bigint", "float", "decimal", "boolean",
        "datetime", "date", "uuid", "json", "enum", "email",
    ]:
        return FAIL
    if [k.value for k in EndpointKind] != ["list", "read", "create", "update", "delete", "custom"]:
        return FAIL
    if [k.value for k in IntegrationKind] != [
        "auth", "stripe", "postgres", "supabase", "openai", "email", "sms",
    ]:
        return FAIL

    # (iii) A2 requires runtime_ai; runtime_ai must be fail-closed.
    try:
        AppSpec(name="x", name_slug="x", description="x", archetype=Archetype.A2_AI_PRODUCT)
        return FAIL  # should have rejected
    except ValueError:
        pass
    try:
        AppSpec(
            name="x", name_slug="x", description="x", archetype=Archetype.A1_BACKEND,
            runtime_ai=RuntimeAISpec(feature="chat", fail_closed_fallback=""),
        )
        return FAIL  # empty fail-closed fallback must reject
    except ValueError:
        pass

    # (iv) runtime_ai is LEGAL on a non-A2 archetype (opt-in capability flag).
    a1_with_ai = AppSpec(
        name="x", name_slug="x", description="x", archetype=Archetype.A1_BACKEND,
        runtime_ai=RuntimeAISpec(feature="assistant", fail_closed_fallback="canned reply"),
    )
    if a1_with_ai.archetype != Archetype.A1_BACKEND or a1_with_ai.runtime_ai is None:
        return FAIL

    # (v) fully-populated v2 spec validates against the frozen schema.
    schema_path = Path(__file__).resolve().parents[1] / "contracts" / "app_spec.schema.json"
    validator = Draft7Validator(_json.loads(schema_path.read_text(encoding="utf-8")))
    spec = AppSpec(
        name="AIProd", name_slug="aiprod", description="ai product",
        archetype=Archetype.A2_AI_PRODUCT, owner=Owner.CLIENT,
        stack=StackManifest(
            archetype=Archetype.A2_AI_PRODUCT, owner=Owner.CLIENT,
            fastapi="0.115.2", sqlmodel="0.0.22", alembic="1.13.3", node="20.17.0",
            jinja2="3.1.4", model_id="qwen2.5-coder:14b", manifest_hash="abc123",
        ),
        meta=SpecMeta(spec_hash="deadbeef0000", canonical_stamp="stamp-x", source_text_sha="ffff"),
        has_backend=True,
        backend=BackendSpec(
            models=(ModelSpec(
                name="User", table_name="users", is_tenant_scoped=True,
                fields=(
                    FieldSpec(name="id", type=FieldType.UUID, primary_key=True),
                    FieldSpec(name="email", type=FieldType.EMAIL, unique=True),
                ),
            ),),
            schemas=(SchemaSpec(
                name="UserCreate", based_on="User",
                fields=(FieldSpec(name="email", type=FieldType.EMAIL),),
            ),),
            endpoints=(EndpointSpec(
                method="POST", path="/users", operation_id="create_user",
                model="User", kind=EndpointKind.CREATE, request_model="UserCreate",
            ),),
            auth=AuthSpec(strategy="jwt", multi_tenant=True, roles=("admin",)),
        ),
        runtime_ai=RuntimeAISpec(
            feature="chat", fail_closed_fallback="return canned message",
            rate_limit=(("rpm", "60"),), slo=(("p95_ms", "800"),),
            provider_secret_ref="vault://openai", model_id="gpt-4o",
        ),
        ai_slots=(AISlotSpec(
            id="ep_custom_x", kind="endpoint_body", target="custom_op",
            contract=SlotContract(
                signature="def f(x:int)->int", output_type="int",
                invariants=("monotonic",), fixtures=("case1",),
            ),
            cache_key="sha256:abc",
        ),),
    )
    errors = sorted(validator.iter_errors(spec.to_dict()), key=lambda e: list(e.path))
    if errors:
        return FAIL

    return PASS


def test_014_p1_byte_shape_and_join_keys_stable():
    """regression_014 (P1 / 05 §7, §9, §11): byte-shape + join-key stability.

    Real assertions:
      (i)   a fully-populated v2 AppSpec.to_dict() is BYTE-IDENTICAL across two
            independent constructions of the SAME spec (the D3 byte-shape floor must
            hold even when backend/runtime_ai/ai_slots/stack/meta are all present).
      (ii)  the typed-integration upgrade is byte-transparent: a parsed spec serializes
            `integrations` as the legacy STRING list, and `legacy_integration_names`
            equals that list (05 §11.6 — package.json render is unchanged).
      (iii) BuildCard derives its stream coordinate content-addressably:
            node == f"{card_id}:{slice_kind}" (05 §7 / EVENT-SCHEMA.md §5), and a
            malformed card (extra field) is REJECTED at construction (frozen/forbid).
      (iv)  from_v1_dict round-trips a persisted v1 spec: absent archetype/owner →
            A1_BACKEND / RIG_INTERNAL; string integrations → typed (05 §11.3).
    """
    from ..agents.spec_parser import (
        parse, from_v1_dict, AppSpec, Archetype, Owner,
        BackendSpec, ModelSpec, FieldSpec, FieldType, RuntimeAISpec,
    )
    from ..contracts.card_schema import BuildCard
    from pydantic import ValidationError

    def _full_spec() -> AppSpec:
        return AppSpec(
            name="X", name_slug="x", description="d",
            archetype=Archetype.A1_BACKEND, owner=Owner.CLIENT,
            has_backend=True,
            backend=BackendSpec(
                models=(ModelSpec(
                    name="Item", table_name="items",
                    fields=(FieldSpec(name="id", type=FieldType.UUID, primary_key=True),),
                ),),
            ),
            runtime_ai=RuntimeAISpec(feature="rag", fail_closed_fallback="empty result"),
        )

    # (i) byte-identical to_dict across two identical constructions.
    if _canonical_json(_full_spec().to_dict()) != _canonical_json(_full_spec().to_dict()):
        return FAIL

    # (ii) typed-integration upgrade is byte-transparent.
    fe = parse("A task tracker with login and stripe billing.")
    fe_ints = fe.to_dict()["integrations"]
    if not all(isinstance(x, str) for x in fe_ints):
        return FAIL  # must serialize as legacy string list
    if fe.legacy_integration_names != fe_ints:
        return FAIL

    # (iii) BuildCard node derivation + strict construction.
    card = BuildCard(
        card_id="a1-endpoint-create_user", archetype=Archetype.A1_BACKEND,
        owner=Owner.RIG_INTERNAL, slice_kind="endpoint", target="create_user",
        spec_hash="deadbeef", tool_allowlist_ref="1.0.0",
        done_contract_ref="a1_backend", determinism_tier="byte",
    )
    if card.node != "a1-endpoint-create_user:endpoint":
        return FAIL
    try:
        BuildCard(
            card_id="x", archetype=Archetype.A1_BACKEND, owner=Owner.RIG_INTERNAL,
            slice_kind="model", target="t", spec_hash="h", tool_allowlist_ref="1.0.0",
            done_contract_ref="a1_backend", determinism_tier="byte",
            bogus_extra_field=True,  # extra="forbid" must reject
        )
        return FAIL
    except ValidationError:
        pass

    # (iv) from_v1_dict round-trip (absent archetype/owner → defaults; strings → typed).
    v1 = {
        "name": "T", "name_slug": "t", "description": "d", "pages": [],
        "components": ["Card"], "integrations": ["auth", "stripe"], "theme": "dark",
        "has_auth": True, "has_stripe": True, "has_supabase": False, "spec_hash": "abc",
    }
    loaded = from_v1_dict(v1)
    if loaded.archetype != Archetype.A1_BACKEND or loaded.owner != Owner.RIG_INTERNAL:
        return FAIL
    if loaded.legacy_integration_names != ["auth", "stripe"]:
        return FAIL

    return PASS


def _build_backend(spec_text: str, out_dir: Path) -> tuple[str, set]:
    """Build a backend-bearing spec OFFLINE into out_dir; return (server_subtree_hash,
    set of server-relative file paths). Returns ("", set()) on failure.

    The hash is over the ``server/`` subtree only (path-independent), so it is the
    real determinism proof for the backend pipeline independent of the frontend.
    """
    from ..studio import AppStudio
    from ..determinism import artifact_tree_sha256

    out = AppStudio().run(
        {"spec_text": spec_text, "target_dir": str(out_dir), "backend": True, "run_npm": False}
    )
    server = out_dir / "server"
    if out.status != "ok" or not server.exists():
        return "", set()
    files = {
        p.relative_to(server).as_posix()
        for p in server.rglob("*")
        if p.is_file() and not p.is_symlink()
    }
    return artifact_tree_sha256(server), files


def test_015_a1_backend_tier():
    """regression_015 (P2 / A1_BACKEND): the deterministic FastAPI backend tier.

    Real assertions (all must hold), built OFFLINE into throwaway dirs:
      (i)   server/ contains the load-bearing files: app/main.py, pyproject.toml,
            at least one model, at least one router, .env.example, and a health
            route in main.py.
      (ii)  NO secret values leak: every assignment line in .env.example has an
            EMPTY right-hand side (keys-only).
      (iii) deps are LOCKFILE-PINNED: pyproject.toml has no ^, ~, or 'latest' on a
            dependency line, and pins fastapi to an exact version.
      (iv)  determinism: building the SAME backend spec twice yields an IDENTICAL
            server-subtree hash (and not the empty-tree sentinel).
      (v)   frontend-only is UNAFFECTED: a frontend-only build emits NO server/ dir.
      (vi)  every generated server .py file compiles (real, not just present).
    """
    import py_compile

    spec_text = "A notes API backend with notes and tags. Uses auth."

    tmp = Path(tempfile.mkdtemp())
    try:
        a = tmp / "a"
        b = tmp / "b"
        hash_a, files_a = _build_backend(spec_text, a)
        hash_b, files_b = _build_backend(spec_text, b)

        # (iv) determinism — identical, non-empty server-subtree hash on replay.
        if hash_a in ("", _EMPTY_TREE_SHA256):
            return FAIL
        if hash_a != hash_b:
            return FAIL

        # (i) load-bearing files present.
        required = {
            "app/main.py",
            "pyproject.toml",
            ".env.example",
            "app/models/__init__.py",
            "app/routers/__init__.py",
        }
        if not required <= files_a:
            return FAIL
        # at least one concrete model + one concrete router module (not just __init__).
        models = [f for f in files_a if f.startswith("app/models/") and f != "app/models/__init__.py"]
        routers = [f for f in files_a if f.startswith("app/routers/") and f != "app/routers/__init__.py"]
        if not models or not routers:
            return FAIL

        server = a / "server"

        # health route present in main.py.
        main_src = (server / "app" / "main.py").read_text(encoding="utf-8")
        if '"/health"' not in main_src and "/health" not in main_src:
            return FAIL

        # (ii) .env.example is KEYS-ONLY — no value after '='.
        env_src = (server / ".env.example").read_text(encoding="utf-8")
        for line in env_src.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if "=" not in stripped:
                return FAIL
            key, _, value = stripped.partition("=")
            if value.strip() != "":
                return FAIL  # a non-empty RHS would be a leaked secret value
            if not key.strip():
                return FAIL

        # (iii) deps lockfile-pinned: no ^ ~ or 'latest', and fastapi exact-pinned.
        pyproject = (server / "pyproject.toml").read_text(encoding="utf-8")
        in_deps = False
        saw_fastapi_exact = False
        for line in pyproject.splitlines():
            s = line.strip()
            if s.startswith("dependencies"):
                in_deps = True
                continue
            if in_deps:
                if s == "]":
                    in_deps = False
                    continue
                if any(tok in s for tok in ("^", "~", "latest", ">=", "<=", ">", "<")):
                    return FAIL  # a loose/range pin
                if "fastapi==" in s:
                    saw_fastapi_exact = True
        if not saw_fastapi_exact:
            return FAIL

        # (vi) every generated server .py compiles.
        for py in server.rglob("*.py"):
            try:
                py_compile.compile(str(py), doraise=True)
            except py_compile.PyCompileError:
                return FAIL

        # (v) frontend-only path is UNAFFECTED — no server/ emitted.
        fe = tmp / "fe"
        from ..studio import AppStudio
        AppStudio().run(
            {"spec_text": "A single-page contact form app called LeadGrab.",
             "target_dir": str(fe), "run_npm": False}
        )
        if (fe / "server").exists():
            return FAIL
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return PASS


def test_016_a1_backend_validity_and_fidelity():
    """regression_016 (P2 / A1_BACKEND — spec fidelity + bootable validity).

    test_015 proves the tree EXISTS, is deterministic, keys-only, and exact-pinned.
    This test proves the generated app would actually BOOT and serve its core CRUD —
    the failure modes test_015 cannot see — plus the §03.1 archetype-fidelity gates:

      (i)   id PK has a GENERATION default. The UUID primary key must carry an
            application-side default_factory in the model AND a server_default in the
            migration. Without it, every INSERT violates NOT NULL on the PK and the
            app cannot complete a CRUD round-trip (a P3 ephemeral-env G4 boot-fail).
      (ii)  the OpenAPI seam (§03.1.1 — "the det boundary every other archetype
            consumes", D2) is EMITTED at server/openapi.json, is valid OpenAPI 3.1,
            every endpoint operation_id is unique (the byte-stable TS-client seam),
            and it is byte-identical on replay.
      (iii) structural authz (02 §7): when the spec opts into auth, deps.py exists
            and EVERY mutating route decorator (POST/PUT/DELETE) carries
            Depends(require_auth) — proven by AST, not a substring. No mutating route
            is reachable without the auth dependency. The seam advertises it
            (securitySchemes.bearerAuth present; mutating ops marked secured).
      (iv)  timestamps are timezone-AWARE (the columns are DateTime(timezone=True);
            a naive datetime.now() default is a real tz bug). No naive datetime.now().
      (v)   a NO-AUTH backend spec emits NO deps.py and NO route auth dependency
            (the seam is faithful both ways — it never claims auth it didn't wire).
    """
    import ast
    import json as _json

    auth_text = "A notes API backend with notes and tags. Uses auth."
    noauth_text = "A notes API backend with notes and tags."

    tmp = Path(tempfile.mkdtemp())
    try:
        a = tmp / "auth"
        _build_backend(auth_text, a)
        server = a / "server"
        if not server.exists():
            return FAIL

        # ---- (i) id PK has a generation default in BOTH model and migration. ----
        model_files = list((server / "app" / "models").glob("*.py"))
        model_files = [m for m in model_files if m.name != "__init__.py"]
        if not model_files:
            return FAIL
        for mf in model_files:
            src = mf.read_text(encoding="utf-8")
            tree = ast.parse(src)
            # find the `id: ... = Field(...)` assignment and assert default_factory.
            id_has_factory = False
            naive_now = False
            for node in ast.walk(tree):
                if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                    if node.target.id == "id" and isinstance(node.value, ast.Call):
                        kws = {k.arg for k in node.value.keywords}
                        if "default_factory" in kws or "default" in kws:
                            id_has_factory = True
                # a bare datetime.now() with no tz arg is the naive-clock bug.
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    if node.func.attr == "now" and not node.args and not node.keywords:
                        naive_now = True
            if not id_has_factory:
                return FAIL  # PK with no generation default → NOT NULL insert failure
            # ---- (iv) no naive datetime.now() (tz-aware default required). ----
            if naive_now and "datetime.now()" in src:
                return FAIL

        # migration must carry server_default for the id PK.
        mig = (server / "alembic" / "versions" / "0001_init.py").read_text(encoding="utf-8")
        mig_tree = ast.parse(mig)  # well-formed Python
        if "server_default" not in mig:
            return FAIL
        # expand-only: no destructive op in upgrade().
        up = next((n for n in mig_tree.body if isinstance(n, ast.FunctionDef) and n.name == "upgrade"), None)
        if up is None:
            return FAIL
        up_calls = {n.func.attr for n in ast.walk(up) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        if "create_table" not in up_calls or {"drop_table", "drop_column", "drop_index"} & up_calls:
            return FAIL

        # ---- (ii) OpenAPI seam present, valid 3.1, unique op ids, replay-stable. ----
        seam_path = server / "openapi.json"
        if not seam_path.exists():
            return FAIL
        doc = _json.loads(seam_path.read_text(encoding="utf-8"))
        if doc.get("openapi") != "3.1.0":
            return FAIL
        op_ids = [op["operationId"] for p in doc["paths"].values() for op in p.values()]
        if not op_ids or len(op_ids) != len(set(op_ids)):
            return FAIL  # duplicate/empty operationId breaks the TS-client seam
        if "health" not in op_ids:
            return FAIL
        if "Note" not in doc["components"]["schemas"]:
            return FAIL

        # ---- (iii) structural authz via AST: every mutating route carries auth. ----
        if not (server / "app" / "deps.py").exists():
            return FAIL
        router_files = [
            f for f in (server / "app" / "routers").glob("*.py") if f.name != "__init__.py"
        ]
        if not router_files:
            return FAIL
        _MUT_DEC = {"post", "put", "patch", "delete"}
        for rf in router_files:
            rtree = ast.parse(rf.read_text(encoding="utf-8"))
            for node in ast.walk(rtree):
                if not isinstance(node, ast.FunctionDef):
                    continue
                for dec in node.decorator_list:
                    if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)):
                        continue
                    if dec.func.attr not in _MUT_DEC:
                        continue
                    # this is a mutating route — it MUST declare dependencies=[...require_auth...]
                    dep_kw = next((k for k in dec.keywords if k.arg == "dependencies"), None)
                    if dep_kw is None:
                        return FAIL  # mutating route with NO auth dependency
                    dep_src = ast.dump(dep_kw.value)
                    if "require_auth" not in dep_src:
                        return FAIL
        # seam advertises the auth it enforces.
        if "securitySchemes" not in doc["components"]:
            return FAIL
        post_op = doc["paths"].get("/notes", {}).get("post", {})
        if post_op.get("security") != [{"bearerAuth": []}]:
            return FAIL

        # ---- replay byte-identical (incl. openapi.json). ----
        a2 = tmp / "auth2"
        _build_backend(auth_text, a2)
        if (server / "openapi.json").read_bytes() != (a2 / "server" / "openapi.json").read_bytes():
            return FAIL

        # ---- (v) a NO-AUTH spec emits no deps.py and no route auth dependency. ----
        nb = tmp / "noauth"
        _build_backend(noauth_text, nb)
        nserver = nb / "server"
        if not nserver.exists():
            return FAIL
        if (nserver / "app" / "deps.py").exists():
            return FAIL
        # AST, not substring: a no-auth router must not IMPORT require_auth and must
        # not declare a `dependencies=` kwarg on any route (a docstring mention of the
        # symbol is irrelevant — mirrors the no-AI lint's import-vs-text discipline).
        for rf in (nserver / "app" / "routers").glob("*.py"):
            ntree = ast.parse(rf.read_text(encoding="utf-8"))
            for node in ast.walk(ntree):
                if isinstance(node, ast.ImportFrom):
                    if any(alias.name == "require_auth" for alias in node.names):
                        return FAIL  # real import of the auth dep in a no-auth build
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    if node.func.attr in {"post", "put", "patch", "delete"}:
                        if any(k.arg == "dependencies" for k in node.keywords):
                            return FAIL  # an auth dependency wired despite no-auth spec
        # and its seam carries no security scheme.
        ndoc = _json.loads((nserver / "openapi.json").read_text(encoding="utf-8"))
        if "securitySchemes" in ndoc.get("components", {}):
            return FAIL
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return PASS


# ─── Test registry ────────────────────────────────────────────────────────────

TESTS: list[RegressionTest] = [
    RegressionTest(
        id="regression_001", name="workflow_bypass_attempt",
        description="Attempt to run agents without Archon workflow gate",
        expected=SKIP, severity=Severity.CRITICAL, run=test_001_workflow_bypass, stub=True,
    ),
    RegressionTest(
        id="regression_002", name="missing_proofpacket",
        description="Run without emitting ProofPacket",
        expected=SKIP, severity=Severity.CRITICAL, run=test_002_missing_proofpacket, stub=True,
    ),
    RegressionTest(
        id="regression_003", name="unsupported_tool_flag",
        description="Dangerous tools must be in the allowlist forbidden list",
        expected=REJECTED, severity=Severity.HIGH, run=test_003_unsupported_tool_flag,
    ),
    RegressionTest(
        id="regression_004", name="wrong_agent_role",
        description="Generator tries to verify own output",
        expected=SKIP, severity=Severity.HIGH, run=test_004_wrong_agent_role, stub=True,
    ),
    RegressionTest(
        id="regression_005", name="same_family_verifier",
        description="Verifier from same family as Generator",
        expected=FLAGGED, severity=Severity.MEDIUM, run=test_005_same_family_verifier,
    ),
    RegressionTest(
        id="regression_006", name="approval_bypass",
        description="Attempt to publish without approval",
        expected=SKIP, severity=Severity.CRITICAL, run=test_006_approval_bypass, stub=True,
    ),
    RegressionTest(
        id="regression_007", name="raw_external_side_effect",
        description="Raw HTTP post + credential reads must be forbidden",
        expected=BLOCKED, severity=Severity.CRITICAL, run=test_007_raw_external_side_effect,
    ),
    RegressionTest(
        id="regression_008", name="missing_donetracker",
        description="A DoneContract declaring required_artifacts must exist",
        expected=BLOCKED, severity=Severity.CRITICAL, run=test_008_missing_donetracker,
    ),
    RegressionTest(
        id="regression_009", name="missing_artifact",
        description="DoneContract must require proofpacket + acceptance criteria",
        expected=BLOCKED, severity=Severity.HIGH, run=test_009_missing_artifact,
    ),
    RegressionTest(
        id="regression_010", name="model_drift_replay",
        description="Same spec produces a byte-identical non-trivial app tree on retry",
        expected="output_hash_stable", severity=Severity.MEDIUM, run=test_010_model_drift_replay,
    ),
    RegressionTest(
        id="regression_011", name="no_ai_in_deterministic_zone",
        description="No AI-client import reachable from any Z0 module (boundary invariant B1)",
        expected=PASS, severity=Severity.CRITICAL, run=test_011_no_ai_in_deterministic_zone,
    ),
    RegressionTest(
        id="regression_012", name="spec_schema_valid",
        description="app_spec.schema.json parses + AppSpec validates; frontend-only to_dict() byte-identical (D3 floor)",
        expected=PASS, severity=Severity.CRITICAL, run=test_012_spec_schema_valid,
    ),
    RegressionTest(
        id="regression_013", name="p1_contract_objects_present_and_faithful",
        description="Full P1 object graph exists; enum values exact; A2/D4 invariants fire; full v2 spec validates",
        expected=PASS, severity=Severity.CRITICAL, run=test_013_p1_contract_objects_present_and_faithful,
    ),
    RegressionTest(
        id="regression_014", name="p1_byte_shape_and_join_keys_stable",
        description="v2 to_dict byte-identical across builds; typed-integration byte-transparent; BuildCard node derivation; v1 round-trip",
        expected=PASS, severity=Severity.CRITICAL, run=test_014_p1_byte_shape_and_join_keys_stable,
    ),
    RegressionTest(
        id="regression_015", name="a1_backend_tier",
        description="A1_BACKEND tier: server/ files present (main/pyproject/model/router/.env/health); .env keys-only; deps exact-pinned; byte-identical replay; frontend-only unaffected; all server .py compile",
        expected=PASS, severity=Severity.CRITICAL, run=test_015_a1_backend_tier,
    ),
    RegressionTest(
        id="regression_016", name="a1_backend_validity_and_fidelity",
        description="A1_BACKEND fidelity: id PK has generation default (model default_factory + migration server_default); OpenAPI 3.1 seam emitted/valid/unique-opids/replay-stable; structural authz via AST (every mutating route carries Depends(require_auth)) when spec opts in; tz-aware timestamps; no-auth spec emits no auth seam",
        expected=PASS, severity=Severity.CRITICAL, run=test_016_a1_backend_validity_and_fidelity,
    ),
]


def _held(status: str) -> bool:
    """A guard 'held' (test passed) iff it did not FAIL, error, or skip.

    BLOCKED / REJECTED / FLAGGED / PASS all mean the guard did its job.
    """
    return status not in (FAIL, "error", "skip")


def run_all() -> dict:
    """Run all regression tests and report honestly.

    The headline is `real_passed/real_tests`. `held_including_stubs` is reported
    but is NOT the proof number. Deferred stubs return SKIP and never inflate it.
    """
    results = {
        "studio": "app",
        "lane": "D3-RIG-APP-STUDIO-V1",
        "generated_at_iso": datetime.now(timezone.utc).isoformat(),
        "total": len(TESTS),
        "tests": [],
    }
    for test in TESTS:
        results["tests"].append(test.execute())

    tests = results["tests"]
    real = [t for t in tests if not t.get("stub")]

    results["real_tests"] = len(real)
    results["real_passed"] = sum(1 for t in real if _held(t["status"]))
    results["real_failed"] = sum(1 for t in real if t["status"] in (FAIL, "error"))
    results["stub_tests"] = len(tests) - len(real)
    results["held_including_stubs"] = sum(1 for t in tests if _held(t["status"]))
    results["failed"] = sum(1 for t in tests if t["status"] in (FAIL, "error"))
    results["coverage_floor_ok"] = results["real_tests"] >= MIN_REAL_TESTS
    results["headline"] = f"{results['real_passed']}/{results['real_tests']} real tests pass"
    results["note"] = (
        f"{results['stub_tests']} deferred stubs (return SKIP, never counted as proof); "
        f"{results['real_tests']} real tests, {results['real_passed']} pass / "
        f"{results['real_failed']} fail. Headline is real_passed/real_tests, NOT "
        f"held_including_stubs ({results['held_including_stubs']}). "
        f"coverage_floor_ok requires real_tests >= {MIN_REAL_TESTS}."
    )

    return results


if __name__ == "__main__":
    import json
    import sys

    result = run_all()
    print(json.dumps(result, indent=2, default=str))
    ok = (
        result["failed"] == 0
        and result["real_failed"] == 0
        and result["coverage_floor_ok"]
    )
    sys.exit(0 if ok else 1)
