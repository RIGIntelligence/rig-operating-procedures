/**
 * IdeDense.tsx — the code-dive / verification lens (06 §3.3). Cool near-black,
 * 3-rail: left (compact graph) + center (code, protagonist) + right (provenance
 * inspector). The densest, most developer-native lens.
 *
 * The spectator law made visible: per-hunk accept/reject RENDER but are DISABLED
 * (the Phase-2 steering socket), shown here precisely because this is the lens a
 * developer would WANT to steer from — so the V1 boundary must be most legible.
 */
import type { ProjectionState } from "../projections/types";
import { StepGraph } from "../panes/StepGraph";
import { CodeView } from "../panes/CodeView";
import { DecisionCard } from "../panes/DecisionCard";
import { ProofGate } from "../panes/ProofGate";
import { StatusStrip } from "../panes/StatusStrip";

interface Props {
  state: ProjectionState;
  focusDecisionId: string | null;
  onFocusDecision: (id: string) => void;
}

export function IdeDense({ state, focusDecisionId, onFocusDecision }: Props) {
  return (
    <div className="lens" data-lens="ide">
      <StatusStrip status={state.status} />
      <div className="ide-grid">
        <section className="pane">
          <div className="pane-hd">
            <h2>Pipeline</h2>
          </div>
          <div className="pane-body">
            <StepGraph graph={state.graph} density="rail" />
          </div>
        </section>

        <section className="pane">
          <div className="pane-hd">
            <h2>Editor</h2>
            <span className="spacer" />
            <span className="tag">read-only · spectator</span>
          </div>
          <div className="pane-body" style={{ display: "flex" }}>
            <CodeView
              code={state.code}
              focusDecisionId={focusDecisionId}
              showHunkControls
              showTabs
            />
          </div>
        </section>

        <section className="pane">
          <div className="pane-hd">
            <h2>Provenance Inspector</h2>
            <span className="spacer" />
            <span className="tag">{state.provenance.decisions.length}</span>
          </div>
          <div className="pane-body">
            <div className="asym">
              <b>Verifier asymmetry:</b> the AI verifier may only DOWNGRADE a
              deterministic pass, never UPGRADE a deterministic fail.
            </div>
            <div className="decisions">
              {state.provenance.decisions.map((d) => (
                <DecisionCard
                  key={d.decisionId}
                  decision={d}
                  focused={d.decisionId === focusDecisionId}
                  onFocus={onFocusDecision}
                />
              ))}
            </div>
            <ProofGate proof={state.proof} />
          </div>
        </section>
      </div>
    </div>
  );
}
