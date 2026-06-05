/**
 * provenance.ts — THE MOAT (06 §3.D). Pure fold over decision.* events.
 * Protagonist of Guided-Trust, right-rail inspector of IDE-Dense, a quadrant of
 * Mission-Control — the same cards, three densities.
 *
 * Every field comes from the event, never narrated. The "why this way" rationale
 * is a fixed property of the vetted template (FLAG-C lean: allowed as provenance,
 * not narration) — it is emitted verbatim by the engine, not written by a model
 * about this run.
 */
import type {
  RigEvent,
  DecisionEmitPayload,
  DecisionChecklistPayload,
  DecisionCachePayload,
} from "../log/types";
import type {
  ProvenanceProjection,
  DecisionView,
  ChecklistView,
  CacheView,
} from "./types";

export function foldProvenance(events: RigEvent[]): ProvenanceProjection {
  const order: string[] = [];
  const byId = new Map<string, DecisionView>();

  for (const ev of events) {
    if (ev.kind === "decision.emit") {
      const p = ev.payload as DecisionEmitPayload;
      if (!byId.has(p.decision_id)) order.push(p.decision_id);
      const prev = byId.get(p.decision_id);
      byId.set(p.decision_id, {
        decisionId: p.decision_id,
        kind: p.kind,
        source: p.source,
        rationale: p.rationale,
        question: p.question ?? null,
        tag: p.tag ?? null,
        lines: p.lines ?? [],
        node: ev.node,
        checklist: prev?.checklist ?? null,
        cache: prev?.cache ?? null,
        seq: ev.seq,
      });
    } else if (ev.kind === "decision.checklist") {
      const p = ev.payload as DecisionChecklistPayload;
      const checklist: ChecklistView = {
        name: p.name,
        score: p.score,
        items: p.items ?? [],
      };
      attach(byId, order, p.decision_id, ev.seq, { checklist });
    } else if (ev.kind === "decision.cache") {
      const p = ev.payload as DecisionCachePayload;
      const cache: CacheView = {
        cacheKey: p.cache_key,
        replayed: p.replayed,
        propertyFuzz: p.property_fuzz,
        model: p.model ?? null,
      };
      attach(byId, order, p.decision_id, ev.seq, { cache });
    }
  }

  const decisions = order.map((id) => byId.get(id)!);
  return {
    decisions,
    detCount: decisions.filter((d) => d.kind === "det").length,
    aiCount: decisions.filter((d) => d.kind === "ai").length,
    ossCount: decisions.filter((d) => d.kind === "oss").length,
  };
}

/**
 * Attach a checklist/cache to its decision. A checklist may arrive BEFORE its
 * emit (the engine can run the check first); we create a placeholder so the data
 * is never dropped — narration-by-omission is forbidden.
 */
function attach(
  byId: Map<string, DecisionView>,
  order: string[],
  decisionId: string,
  seq: number,
  patch: Partial<DecisionView>,
): void {
  const cur = byId.get(decisionId);
  if (cur) {
    byId.set(decisionId, { ...cur, ...patch });
    return;
  }
  order.push(decisionId);
  byId.set(decisionId, {
    decisionId,
    kind: "det",
    source: "(pending emit)",
    rationale: "",
    question: null,
    tag: null,
    lines: [],
    node: null,
    checklist: null,
    cache: null,
    seq,
    ...patch,
  });
}
