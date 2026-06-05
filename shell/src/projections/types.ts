/**
 * projections/types.ts — the shape of the five shared projections (06 §3.A–§3.E).
 *
 * A projection is a PURE fold `(events[0..cursorSeq]) -> state`. The three lenses
 * compose these five; switching lens re-folds the SAME prefix — never a second
 * data source. So a customer can never see a "pass" the engineer's lens calls a
 * "fail": they are the same bytes, projected.
 */
import type { NodeKind, Source } from "../log/types";

// ── graph projection (06 §3.A) ───────────────────────────────────────────────

export type NodeState = "done" | "active" | "pending" | "fail" | "skip";

export interface GraphNode {
  id: string;
  title: string;
  lane: string;
  kind: NodeKind;
  state: NodeState;
  /** duration in ms, derived from ts_mono deltas (live UX only). */
  durationMs: number | null;
  after: string[];
  stepNo: number;
}

export interface GraphProjection {
  nodes: GraphNode[];
  activeNodeId: string | null;
  doneCount: number;
  totalCount: number;
}

// ── code projection (06 §3.B) ────────────────────────────────────────────────

export interface CodeLine {
  line: number;
  op: "add" | "del" | "ctx";
  text: string;
  /** the decision_id that authored this line, for the code↔provenance link. */
  decisionId: string | null;
}

export interface CodeFile {
  path: string;
  lang: string;
  lines: CodeLine[];
  open: boolean;
  /** the engine's anchor (sha256 of the file on disk), once the file closed. */
  anchor: string | null;
  /** the renderer's own hash of its accumulated buffer (set by the verifier). */
  rendererHash: string | null;
  /** "verified" | "mismatch" | "streaming" — the anchor-law verdict. */
  integrity: "verified" | "mismatch" | "streaming";
}

export interface CodeProjection {
  files: CodeFile[];
  activePath: string | null;
}

// ── provenance projection (THE MOAT — 06 §3.D) ───────────────────────────────

export interface ChecklistView {
  name: string;
  score: string;
  items: { id: string; status: "ok" | "no" | "skip" | "pending" }[];
}

export interface CacheView {
  cacheKey: string;
  replayed: boolean;
  propertyFuzz: string;
  model: string | null;
}

export interface DecisionView {
  decisionId: string;
  kind: NodeKind;
  /** the cited origin (template path + pin / OSS source / AI cache key). */
  source: string;
  rationale: string;
  question: string | null;
  tag: string | null;
  lines: number[];
  node: string | null;
  checklist: ChecklistView | null;
  cache: CacheView | null;
  seq: number;
}

export interface ProvenanceProjection {
  decisions: DecisionView[];
  detCount: number;
  aiCount: number;
  ossCount: number;
}

// ── proof projection (the hard-AND gate — 06 §3.C) ───────────────────────────

export type GateRowState = "pass" | "fail" | "skip" | "error" | "running" | "queued";

export interface GateRow {
  gateId: string;
  label: string;
  detail: string;
  state: GateRowState;
  exitCode: number | null;
  blocking: boolean;
  boundTo: string | null;
  tool: string | null;
}

export interface ProofProjection {
  gates: GateRow[];
  passed: number;
  total: number;
  /** the seal goes green ONLY on proof.packet_seal (the engine's verdict). */
  sealed: boolean;
  packetSha256: string | null;
}

// ── status projection (run.* strip — 06 §3.E) ────────────────────────────────

export interface StatusProjection {
  runId: string | null;
  archetype: string | null;
  owner: string | null;
  status: string;
  currentNode: string | null;
  currentGate: string | null;
  /** the share of decisions that are deterministic-origin (rendered as det%). */
  deterministicPct: number | null;
  aiSlotsFilled: number;
  cacheHits: number;
  cacheTotal: number;
  tokens: number;
  usd: number | null;
  stopped: boolean;
  sealed: boolean;
  specHash: string | null;
}

// ── the composite state every lens reads ─────────────────────────────────────

export interface ProjectionState {
  graph: GraphProjection;
  code: CodeProjection;
  provenance: ProvenanceProjection;
  proof: ProofProjection;
  status: StatusProjection;
  /** the cursor this state was folded at — the binding replay coordinate. */
  cursorSeq: number;
  /** coarse provenance counts by envelope source, for the status det%. */
  sourceCounts: Record<Source, number>;
}
