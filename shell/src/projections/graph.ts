/**
 * graph.ts — the `graph` projection (06 §3.A). Pure fold over node.* events.
 * Centerpiece of Mission-Control; left rail of IDE-Dense; progress rail of
 * Guided-Trust. The step set is per-archetype and comes from the engine — the
 * projection draws whatever node.* events arrive (new archetype → just works).
 */
import type { RigEvent, NodeEnterPayload, NodeExitPayload, NodeKindPayload } from "../log/types";
import type { GraphProjection, GraphNode, NodeState } from "./types";

export function foldGraph(events: RigEvent[]): GraphProjection {
  // Preserve first-seen order (== seq order, since events are seq-sorted).
  const order: string[] = [];
  const byId = new Map<string, GraphNode>();
  let activeNodeId: string | null = null;

  for (const ev of events) {
    if (ev.kind === "node.enter") {
      const p = ev.payload as NodeEnterPayload;
      if (!byId.has(p.node)) {
        order.push(p.node);
        byId.set(p.node, {
          id: p.node,
          title: p.title ?? prettify(p.node),
          lane: p.lane ?? "BUILD",
          kind: p.kind,
          state: "active",
          durationMs: null,
          after: p.after ?? [],
          stepNo: order.length,
        });
      } else {
        update(byId, p.node, { state: "active", kind: p.kind });
      }
      activeNodeId = p.node;
    } else if (ev.kind === "node.exit") {
      const p = ev.payload as NodeExitPayload;
      const state: NodeState =
        p.status === "done" ? "done" : p.status === "fail" ? "fail" : "skip";
      update(byId, p.node, {
        state,
        durationMs: nsToMs(p.duration_mono),
      });
      if (activeNodeId === p.node) activeNodeId = null;
    } else if (ev.kind === "node.kind") {
      const p = ev.payload as NodeKindPayload;
      if (byId.has(p.node)) update(byId, p.node, { kind: p.kind });
    }
  }

  const nodes = order.map((id) => byId.get(id)!);
  const doneCount = nodes.filter((n) => n.state === "done").length;
  return { nodes, activeNodeId, doneCount, totalCount: nodes.length };
}

function update(
  byId: Map<string, GraphNode>,
  id: string,
  patch: Partial<GraphNode>,
): void {
  const cur = byId.get(id);
  if (cur) byId.set(id, { ...cur, ...patch });
}

function nsToMs(ns: number): number {
  // ts_mono is "monotonic ns since run start"; durations are derived for live UX
  // only (never part of the replay-determinism hash).
  return Math.round(ns / 1_000_000);
}

function prettify(nodeId: string): string {
  // node ids derive as `${card_id}:${slice_kind}`; the human title falls back to
  // the last segment. The engine SHOULD supply `title`; this is only a fallback.
  const tail = nodeId.includes(":") ? nodeId.split(":").pop()! : nodeId;
  return tail.replace(/[-_]/g, " ");
}
