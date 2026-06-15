import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function StepGraph({ graph, density = "full" }) {
    if (graph.nodes.length === 0) {
        return _jsx("div", { className: "no-run", children: "no nodes yet \u2014 waiting for node.* events" });
    }
    const lanes = groupByLane(graph.nodes);
    return (_jsx("div", { className: "graph", children: lanes.map(([lane, nodes]) => (_jsxs("div", { className: "lane", children: [_jsx("div", { className: "lane-label", children: lane }), _jsx("div", { className: "lane-row", children: nodes.map((n) => (_jsx(NodeCard, { node: n, compact: density === "rail" }, n.id))) })] }, lane))) }));
}
function NodeCard({ node, compact }) {
    return (_jsxs("div", { className: `node ${node.state}`, title: node.id, children: [_jsxs("div", { className: "nh", children: [_jsx("span", { className: "step-no", children: String(node.stepNo).padStart(2, "0") }), _jsx("span", { className: "nt", children: node.title }), _jsx("span", { className: `kindbadge ${node.kind}`, children: node.kind })] }), !compact && (_jsx("div", { className: "nmeta", children: _jsx("span", { children: node.state === "active"
                        ? "streaming"
                        : node.durationMs !== null
                            ? `${(node.durationMs / 1000).toFixed(1)}s`
                            : node.state }) }))] }));
}
function groupByLane(nodes) {
    const order = [];
    const map = new Map();
    for (const n of nodes) {
        if (!map.has(n.lane)) {
            order.push(n.lane);
            map.set(n.lane, []);
        }
        map.get(n.lane).push(n);
    }
    return order.map((lane) => [lane, map.get(lane)]);
}
/** Progress-rail abstraction of the graph (Guided-Trust). */
export function ProgressRail({ graph }) {
    const pct = graph.totalCount > 0
        ? Math.round((graph.doneCount / graph.totalCount) * 100)
        : 0;
    return (_jsxs("div", { className: "progress-rail", children: [_jsx("div", { className: "bar", children: _jsx("i", { style: { width: `${pct}%` } }) }), _jsxs("div", { className: "cap", children: [graph.doneCount, " / ", graph.totalCount, " steps complete \u00B7 ", pct, "%", graph.activeNodeId ? ` · building ${graph.activeNodeId}` : ""] })] }));
}
