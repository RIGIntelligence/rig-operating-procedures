/**
 * status.ts — the `status` projection (06 §3.E). Pure fold over run.* events
 * (plus a derived det% from the decision stream). Appears as a status strip
 * (Mission-Control / IDE-Dense) or an abstracted progress rail (Guided-Trust).
 *
 * Every number traces to an event field — det% is the share of emitted decisions
 * whose kind is deterministic; cache hit-rate is counted from decision.cache
 * replay flags. None of these are invented; they are folded from real events.
 */
import type {
  RigEvent,
  RunStartPayload,
  RunStatusPayload,
  RunCostPayload,
  DecisionEmitPayload,
  DecisionCachePayload,
  Source,
} from "../log/types";
import type { StatusProjection } from "./types";

const EMPTY_SOURCE_COUNTS: Record<Source, number> = {
  deterministic_template: 0,
  ai_authored: 0,
  vetted_oss: 0,
  engine: 0,
};

export function foldStatus(events: RigEvent[]): {
  status: StatusProjection;
  sourceCounts: Record<Source, number>;
} {
  let runId: string | null = null;
  let archetype: string | null = null;
  let owner: string | null = null;
  let specHash: string | null = null;
  let status = "INITIALIZING";
  let currentNode: string | null = null;
  let currentGate: string | null = null;
  let tokens = 0;
  let usd: number | null = null;
  let stopped = false;
  let sealed = false;

  let detDecisions = 0;
  let totalDecisions = 0;
  let aiSlotsFilled = 0;
  let cacheHits = 0;
  let cacheTotal = 0;

  const sourceCounts: Record<Source, number> = { ...EMPTY_SOURCE_COUNTS };

  for (const ev of events) {
    if (ev.source && ev.source in sourceCounts) {
      sourceCounts[ev.source] += 1;
    }
    switch (ev.kind) {
      case "run.start": {
        const p = ev.payload as RunStartPayload;
        runId = ev.run_id;
        archetype = p.archetype;
        owner = p.owner;
        specHash = p.spec_hash;
        status = "BUILDING";
        break;
      }
      case "run.status": {
        const p = ev.payload as RunStatusPayload;
        status = p.status;
        currentNode = p.current_node;
        currentGate = p.current_gate;
        break;
      }
      case "run.cost": {
        const p = ev.payload as RunCostPayload;
        tokens = p.tokens;
        if (typeof p.usd === "number") usd = p.usd;
        break;
      }
      case "run.stop":
        stopped = true;
        status = "HALTED";
        break;
      case "run.sealed":
        sealed = true;
        status = "SEALED";
        break;
      case "decision.emit": {
        const p = ev.payload as DecisionEmitPayload;
        totalDecisions += 1;
        if (p.kind === "det") detDecisions += 1;
        if (p.kind === "ai") aiSlotsFilled += 1;
        break;
      }
      case "decision.cache": {
        const p = ev.payload as DecisionCachePayload;
        cacheTotal += 1;
        if (p.replayed) cacheHits += 1;
        break;
      }
      default:
        break;
    }
    if (ev.run_id && !runId) runId = ev.run_id;
  }

  const deterministicPct =
    totalDecisions > 0
      ? Math.round((detDecisions / totalDecisions) * 1000) / 10
      : null;

  return {
    status: {
      runId,
      archetype,
      owner,
      status,
      currentNode,
      currentGate,
      deterministicPct,
      aiSlotsFilled,
      cacheHits,
      cacheTotal,
      tokens,
      usd,
      stopped,
      sealed,
      specHash,
    },
    sourceCounts,
  };
}
