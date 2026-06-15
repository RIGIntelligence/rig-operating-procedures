export function foldGraph(events) {
    // Preserve first-seen order (== seq order, since events are seq-sorted).
    const order = [];
    const byId = new Map();
    let activeNodeId = null;
    for (const ev of events) {
        if (ev.kind === "node.enter") {
            const p = ev.payload;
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
            }
            else {
                update(byId, p.node, { state: "active", kind: p.kind });
            }
            activeNodeId = p.node;
        }
        else if (ev.kind === "node.exit") {
            const p = ev.payload;
            const state = p.status === "done" ? "done" : p.status === "fail" ? "fail" : "skip";
            update(byId, p.node, {
                state,
                durationMs: nsToMs(p.duration_mono),
            });
            if (activeNodeId === p.node)
                activeNodeId = null;
        }
        else if (ev.kind === "node.kind") {
            const p = ev.payload;
            if (byId.has(p.node))
                update(byId, p.node, { kind: p.kind });
        }
    }
    const nodes = order.map((id) => byId.get(id));
    const doneCount = nodes.filter((n) => n.state === "done").length;
    return { nodes, activeNodeId, doneCount, totalCount: nodes.length };
}
function update(byId, id, patch) {
    const cur = byId.get(id);
    if (cur)
        byId.set(id, { ...cur, ...patch });
}
function nsToMs(ns) {
    // ts_mono is "monotonic ns since run start"; durations are derived for live UX
    // only (never part of the replay-determinism hash).
    return Math.round(ns / 1_000_000);
}
function prettify(nodeId) {
    // node ids derive as `${card_id}:${slice_kind}`; the human title falls back to
    // the last segment. The engine SHOULD supply `title`; this is only a fallback.
    const tail = nodeId.includes(":") ? nodeId.split(":").pop() : nodeId;
    return tail.replace(/[-_]/g, " ");
}
