/**
 * make-fixture.mjs — generate tests/fixtures/a2-ai-run.jsonl, an AI-coverage
 * fixture used ONLY by the test suite.
 *
 * NOTE: the SHIPPED run is `public/sample-run.jsonl`, a REAL recorded run the
 * Part A engine produces (a fully-deterministic A1 backend with no AI slots).
 * This script does NOT touch that file. It writes a second, A2-style run that
 * exercises the AI / decision.cache code paths the real A1 fixture does not, so
 * the shell's AI-provenance rendering is still covered.
 *
 * The fixture obeys EVENT-SCHEMA exactly: closed kinds, monotonic gap-free seq
 * (0-indexed, matching the engine), the provenance moat fields, and
 * node.code.anchor hashes that the shell's own verifier reproduces (so the
 * disk-anchor badge reads "verified", not "mismatch").
 *
 * Run: node scripts/make-fixture.mjs
 * It computes each file's anchor with the SAME sha256-over-(add+ctx joined-by-\n)
 * convention the shell's verifyAnchors() uses, so the fixture is self-consistent.
 */
import { createHash } from "node:crypto";
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));
const OUT = join(__dirname, "..", "tests", "fixtures", "a2-ai-run.jsonl");

const RUN_ID = "a2-0c7f19";
// 0-indexed seq to match the Part A engine's convention (its real run starts at 0).
let seq = -1;
let tsMono = 0;
const events = [];

function payloadHash(payload) {
  // canonical-ish: sorted keys, tight separators (mirrors proof.py _canonical_json)
  const canon = JSON.stringify(payload, Object.keys(payload).sort());
  return "sha256:" + createHash("sha256").update(canon, "utf-8").digest("hex");
}

function emit(kind, node, payload, extra = {}) {
  seq += 1;
  tsMono += 1200 + Math.floor(Math.random() * 0); // deterministic-ish (no randomness used)
  const ev = {
    v: 1,
    seq,
    run_id: RUN_ID,
    ts_mono: tsMono,
    kind,
    node: node,
    card_id: extra.card_id ?? null,
    zone: extra.zone ?? "Z0",
    source: extra.source ?? "engine",
    payload,
    payload_hash: payloadHash(payload),
    ...(extra.anchor ? { anchor: extra.anchor } : {}),
    ...(extra.proof_ref ? { proof_ref: extra.proof_ref } : {}),
  };
  events.push(ev);
  return ev;
}

// File anchor = sha256 over the surviving (add+ctx) line text joined by "\n",
// matching the shell's verifyAnchors().
function anchorFor(lines) {
  const buffer = lines
    .filter((l) => l.op !== "del")
    .map((l) => l.text)
    .join("\n");
  return "sha256:" + createHash("sha256").update(buffer, "utf-8").digest("hex");
}

// ── run.start ────────────────────────────────────────────────────────────────
emit(
  "run.start",
  null,
  {
    archetype: "A2 · FastAPI typed backend",
    owner: "RIG-internal",
    spec_hash: "7c41f9e",
    stack_manifest_sha: "sha256:a1b9f3c0",
  },
  { source: "engine" },
);
emit("run.status", null, {
  status: "BUILDING",
  current_node: null,
  current_gate: null,
});

// ── node graph (SPEC / DATA LAYER / SURFACE / PROOF GATE) ─────────────────────
const NODES = [
  { id: "spec-parse:scaffold", title: "spec-parse", lane: "SPEC", kind: "det", after: [], dur: 400_000 },
  { id: "archetype-bind:scaffold", title: "archetype-bind", lane: "SPEC", kind: "det", after: ["spec-parse:scaffold"], dur: 100_000 },
  { id: "spec-validate:scaffold", title: "spec-validate", lane: "SPEC", kind: "det", after: ["archetype-bind:scaffold"], dur: 300_000 },
  { id: "db-schema:model", title: "db-schema", lane: "DATA LAYER", kind: "det", after: ["spec-validate:scaffold"], dur: 1_100_000 },
  { id: "migrations:migration", title: "migrations", lane: "DATA LAYER", kind: "det", after: ["db-schema:model"], dur: 700_000 },
  { id: "models:model", title: "models", lane: "DATA LAYER", kind: "det", after: ["db-schema:model"], dur: 900_000 },
  { id: "schemas-dto:model", title: "schemas/dto", lane: "SURFACE", kind: "det", after: ["models:model"], dur: 700_000 },
];

for (const n of NODES) {
  emit("node.enter", n.id, { node: n.id, kind: n.kind, after: n.after, title: n.title, lane: n.lane }, { card_id: n.id.split(":")[0], source: n.kind === "det" ? "deterministic_template" : "engine", zone: "Z0" });
  emit("node.exit", n.id, { node: n.id, status: "done", duration_mono: n.dur }, { card_id: n.id.split(":")[0] });
}

// ── api-routes: the ACTIVE node with streaming code (the centerpiece) ─────────
const API = { id: "api-routes:endpoint", title: "api-routes", lane: "SURFACE", kind: "det", after: ["schemas-dto:model"], card: "a2-endpoint-create_user" };
emit("node.enter", API.id, { node: API.id, kind: API.kind, after: API.after, title: API.title, lane: API.lane }, { card_id: API.card, source: "deterministic_template", zone: "Z0" });

// streaming code into routes/users.py — a real diff matching the mock
const PATH = "server/app/api/routes/users.py";
emit("node.code.open", API.id, { path: PATH, lang: "python" }, { card_id: API.card, source: "deterministic_template", zone: "Z1" });

const CODE = [
  { op: "ctx", line: 1, text: "from fastapi import APIRouter, Depends, HTTPException, status" },
  { op: "ctx", line: 2, text: "from sqlmodel import Session, select" },
  { op: "ctx", line: 3, text: "from app.api.deps import get_session, get_current_active_user" },
  { op: "ctx", line: 4, text: "from app.models.user import User" },
  { op: "del", line: 5, text: "from app.schemas.user import UserRead" },
  { op: "add", line: 5, text: "from app.schemas.user import UserRead, UserCreate, UserUpdate" },
  { op: "ctx", line: 6, text: "from app.core.security import hash_password" },
  { op: "ctx", line: 7, text: "" },
  { op: "ctx", line: 8, text: 'router = APIRouter(prefix="/users", tags=["users"])' },
  { op: "ctx", line: 9, text: "" },
  { op: "add", line: 11, text: '@router.post("/", response_model=UserRead, status_code=201)' },
  { op: "add", line: 12, text: "def create_user(" },
  { op: "add", line: 13, text: "    payload: UserCreate," },
  { op: "add", line: 14, text: "    session: Session = Depends(get_session)," },
  { op: "add", line: 15, text: ") -> User:" },
  { op: "add", line: 16, text: "    # AI-SLOT[uniqueness-check] · vetted · cached" },
  { op: "add", line: 17, text: "    existing = session.exec(" },
  { op: "add", line: 18, text: "        select(User).where(User.email == payload.email)" },
  { op: "add", line: 19, text: "    ).first()" },
  { op: "add", line: 20, text: "    if existing:" },
  { op: "add", line: 21, text: "        raise HTTPException(" },
  { op: "add", line: 22, text: "            status_code=status.HTTP_409_CONFLICT," },
  { op: "add", line: 23, text: '            detail="email already registered",' },
  { op: "add", line: 24, text: "        )" },
  { op: "add", line: 25, text: "    user = User(" },
  { op: "add", line: 26, text: "        email=payload.email," },
  { op: "add", line: 27, text: "        hashed_password=hash_password(payload.password)," },
  { op: "add", line: 28, text: "    )" },
  { op: "add", line: 29, text: "    session.add(user)" },
  { op: "add", line: 30, text: "    session.commit()" },
  { op: "add", line: 31, text: "    session.refresh(user)" },
  { op: "add", line: 32, text: "    return user" },
];
for (const l of CODE) {
  const zone = l.line >= 16 && l.line <= 19 ? "Z2" : "Z1"; // the AI-slot lines
  emit("node.code.delta", API.id, { path: PATH, hunk: l.text, op: l.op, line: l.line }, { card_id: API.card, source: zone === "Z2" ? "ai_authored" : "deterministic_template", zone });
}
emit("node.code.anchor", API.id, { path: PATH, sha256: anchorFor(CODE) }, { card_id: API.card, anchor: anchorFor(CODE) });
emit("node.exit", API.id, { node: API.id, status: "done", duration_mono: 2_300_000 }, { card_id: API.card });

// ── decisions (THE MOAT) ──────────────────────────────────────────────────────
emit(
  "decision.emit",
  API.id,
  {
    decision_id: "d-route-scaffold",
    kind: "det",
    source: "rig/templates/fastapi/router.py.j2 · pinned 4.2.1",
    rationale:
      "CRUD router shape, status codes & dependency injection are structurally fixed — emitting them from a vetted template means the AI cannot author an unauthenticated mutation.",
    question: "How are /users routes authorized?",
    tag: "structural authz",
    lines: [11, 12, 13, 14, 15],
  },
  { card_id: API.card, source: "deterministic_template", zone: "Z1" },
);
emit(
  "decision.checklist",
  API.id,
  {
    decision_id: "d-route-scaffold",
    name: "auth-hardening",
    score: "8/11",
    items: [
      ...Array.from({ length: 8 }, (_, i) => ({ id: `a${i}`, status: "ok" })),
      { id: "a8", status: "pending" },
      { id: "a9", status: "pending" },
      { id: "a10", status: "pending" },
    ],
  },
  { card_id: API.card, source: "engine", zone: "Z0" },
);
emit(
  "decision.emit",
  API.id,
  {
    decision_id: "d-email-unique",
    kind: "ai",
    source: "key 9f2c4e… · qwen2.5-coder local · replay (not re-rolled)",
    rationale:
      'Business rule "no duplicate email" lives in a pre-validated template hole (~6 lines). Completion is frozen, contract-tested, and replayed byte-identically on the pinned fleet.',
    question: "What stops duplicate user emails?",
    tag: "narrow business logic",
    lines: [16, 17, 18, 19],
  },
  { card_id: API.card, source: "ai_authored", zone: "Z2" },
);
emit(
  "decision.cache",
  API.id,
  {
    decision_id: "d-email-unique",
    cache_key: "9f2c4e…",
    replayed: true,
    property_fuzz: "120/120",
    model: "qwen2.5-coder local",
  },
  { card_id: API.card, source: "ai_authored", zone: "Z2" },
);
emit(
  "decision.emit",
  "migrations:migration",
  {
    decision_id: "d-pw-hash",
    kind: "oss",
    source: "passlib[bcrypt] 1.7.4 via full-stack-fastapi-template · MIT · pinned a1b9f3c · SBOM-tracked",
    rationale:
      "Never hand-roll crypto. Adopted from the A2 spine; CVE-watched in RIG's patch lane (AI-free CVE bumps).",
    question: "How are passwords hashed?",
    tag: "vetted OSS",
    lines: [6],
  },
  { card_id: "a2-endpoint-create_user", source: "vetted_oss", zone: "Z0" },
);
emit(
  "decision.emit",
  "migrations:migration",
  {
    decision_id: "d-migration-safe",
    kind: "det",
    source: "rig/migrations/safe-diff · alembic rev 0002_users · autogenerate off",
    rationale:
      "Schema diff is computed from the model, never guessed. Decoupled image+schema rollback is enforced so a bad deploy reverts cleanly.",
    question: "Is the migration safe to roll back?",
    tag: "expand→backfill→contract",
    lines: [],
  },
  { card_id: "a2-migration", source: "deterministic_template", zone: "Z1" },
);
emit(
  "decision.checklist",
  "migrations:migration",
  {
    decision_id: "d-migration-safe",
    name: "migration-lint",
    score: "6/7",
    items: [
      ...Array.from({ length: 6 }, (_, i) => ({ id: `m${i}`, status: "ok" })),
      { id: "m6", status: "skip" },
    ],
  },
  { card_id: "a2-migration", source: "engine", zone: "Z0" },
);

// ── proof gate (the hard-AND) ─────────────────────────────────────────────────
const ARTIFACT = "sha256:abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789";
function gate(id, label, detail, status, exit, tool, blocking = true) {
  emit("proof.check_start", null, { gate_id: id, label }, { source: "engine" });
  emit(
    "proof.check_result",
    null,
    {
      gate_id: id,
      label,
      detail,
      status,
      exit_code: exit,
      bound_to: ARTIFACT,
      tool: { name: tool.name, version: tool.version },
      stdout_sha: "sha256:1111",
      stderr_sha: "sha256:0000",
      blocking,
    },
    { source: "engine", proof_ref: id },
  );
}
gate("G01.typecheck", "typecheck — mypy --strict", "0 errors · 41 files", "pass", 0, { name: "mypy", version: "1.13.0" });
gate("G02.lint", "lint — ruff", "all rules clean", "pass", 0, { name: "ruff", version: "0.8.4" });
gate("G03.migrate", "migrate — expand/backfill/contract", "rev 0002 applied + reverted clean", "pass", 0, { name: "alembic", version: "1.14.0" });
gate("G04.ephemeral-boot", "ephemeral boot — /health", "spin db → migrate → seed → 200 OK · 1.9s", "pass", 0, { name: "podman", version: "4.9.4" });
gate("G05.e2e", "e2e — pytest + mutation", "37 passed · mutation 0.81", "pass", 0, { name: "pytest", version: "8.3.4" });
gate("G06.load", "load — k6 p95 < 250ms", "p95 212ms · 0 errors", "pass", 0, { name: "k6", version: "0.55.0" });
gate("G07.seal", "seal — hash-bind ProofPacket", "SBOM + SLSA L2 + golden hashes", "pass", 0, { name: "rig-sealer", version: "2.0.0" });

// every blocking gate passed → the engine seals (hard AND)
emit("proof.packet_seal", null, { packet_sha256: ARTIFACT }, { source: "engine", proof_ref: "G07.seal" });
emit("run.cost", null, { tokens: 412, usd: 0.0 });
emit("run.sealed", null, { packet_sha256: ARTIFACT }, { source: "engine" });
emit("run.status", null, { status: "SEALED", current_node: null, current_gate: "G07.seal" });

writeFileSync(OUT, events.map((e) => JSON.stringify(e)).join("\n") + "\n", "utf-8");
console.log(`wrote ${events.length} events (seq 1..${seq}) → ${OUT}`);
