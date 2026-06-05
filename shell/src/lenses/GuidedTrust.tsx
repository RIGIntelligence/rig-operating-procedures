/**
 * GuidedTrust.tsx — the decision-level, shareable lens (06 §3.1). Light editorial
 * surface; the decision-provenance MOAT is the protagonist, with a calm code
 * column and the proof gate as supporting columns. The lens for people who must
 * TRUST the build without diving into the code — and the exportable trust
 * artifact (the customer-facing share).
 *
 * Posture: decision-level only — no @@ hunks, no exit-code noise. Omission is not
 * narration as long as every shown element still traces to an event field.
 */
import type { ProjectionState } from "../projections/types";
import { ProgressRail } from "../panes/StepGraph";
import { CodeView } from "../panes/CodeView";
import { DecisionCard, DecisionLedger } from "../panes/DecisionCard";
import { ProofGate } from "../panes/ProofGate";

interface Props {
  state: ProjectionState;
  focusDecisionId: string | null;
  onFocusDecision: (id: string) => void;
}

export function GuidedTrust({
  state,
  focusDecisionId,
  onFocusDecision,
}: Props) {
  return (
    <div className="lens" data-lens="guided">
      <div className="guided-grid">
        <section className="pane">
          <div className="pane-hd">
            <h2>What we decided &amp; why</h2>
            <span className="spacer" />
            <span className="tag">the shareable trust view</span>
          </div>
          <div className="pane-body">
            <div style={{ padding: "12px 14px 0" }}>
              <ProgressRail graph={state.graph} />
            </div>
            <div className="decisions">
              {state.provenance.decisions.map((d) => (
                <DecisionCard
                  key={d.decisionId}
                  decision={d}
                  focused={d.decisionId === focusDecisionId}
                  showQuestion
                  onFocus={onFocusDecision}
                />
              ))}
            </div>
          </div>
          <DecisionLedger prov={state.provenance} />
        </section>

        <section className="pane">
          <div className="pane-hd">
            <h2>The code, calmly</h2>
            <span className="spacer" />
            <span className="tag">disk-anchored</span>
          </div>
          <div className="pane-body" style={{ display: "flex" }}>
            <CodeView
              code={state.code}
              focusDecisionId={focusDecisionId}
              showTabs={false}
            />
          </div>
        </section>

        <section className="pane">
          <div className="pane-hd">
            <h2>Proof it works</h2>
            <span className="spacer" />
            <span className="tag">every gate real</span>
          </div>
          <div className="pane-body">
            <ProofGate proof={state.proof} />
          </div>
        </section>
      </div>
    </div>
  );
}
