/**
 * StepGraph.tsx — the `graph` projection rendered (06 §3.A).
 * Lanes group the build DAG; every node shows its det/ai/oss kind badge and
 * done|active|pending state. Used at three densities by the three lenses.
 */
import type { GraphProjection, GraphNode } from "../projections/types";

interface Props {
  graph: GraphProjection;
  /** "full" = lane layout (Mission-Control), "rail" = compact list (IDE-Dense). */
  density?: "full" | "rail";
}

export function StepGraph({ graph, density = "full" }: Props) {
  if (graph.nodes.length === 0) {
    return <div className="no-run">no nodes yet — waiting for node.* events</div>;
  }
  const lanes = groupByLane(graph.nodes);
  return (
    <div className="graph">
      {lanes.map(([lane, nodes]) => (
        <div className="lane" key={lane}>
          <div className="lane-label">{lane}</div>
          <div className="lane-row">
            {nodes.map((n) => (
              <NodeCard key={n.id} node={n} compact={density === "rail"} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

function NodeCard({ node, compact }: { node: GraphNode; compact: boolean }) {
  return (
    <div className={`node ${node.state}`} title={node.id}>
      <div className="nh">
        <span className="step-no">
          {String(node.stepNo).padStart(2, "0")}
        </span>
        <span className="nt">{node.title}</span>
        <span className={`kindbadge ${node.kind}`}>{node.kind}</span>
      </div>
      {!compact && (
        <div className="nmeta">
          <span>
            {node.state === "active"
              ? "streaming"
              : node.durationMs !== null
                ? `${(node.durationMs / 1000).toFixed(1)}s`
                : node.state}
          </span>
        </div>
      )}
    </div>
  );
}

function groupByLane(nodes: GraphNode[]): [string, GraphNode[]][] {
  const order: string[] = [];
  const map = new Map<string, GraphNode[]>();
  for (const n of nodes) {
    if (!map.has(n.lane)) {
      order.push(n.lane);
      map.set(n.lane, []);
    }
    map.get(n.lane)!.push(n);
  }
  return order.map((lane) => [lane, map.get(lane)!]);
}

/** Progress-rail abstraction of the graph (Guided-Trust). */
export function ProgressRail({ graph }: { graph: GraphProjection }) {
  const pct =
    graph.totalCount > 0
      ? Math.round((graph.doneCount / graph.totalCount) * 100)
      : 0;
  return (
    <div className="progress-rail">
      <div className="bar">
        <i style={{ width: `${pct}%` }} />
      </div>
      <div className="cap">
        {graph.doneCount} / {graph.totalCount} steps complete · {pct}%
        {graph.activeNodeId ? ` · building ${graph.activeNodeId}` : ""}
      </div>
    </div>
  );
}
