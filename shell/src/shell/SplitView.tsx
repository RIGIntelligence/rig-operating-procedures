/**
 * SplitView.tsx — two lenses at once over ONE shared cursor + ONE log (06 §3.0).
 * Both panes receive the SAME ProjectionState (folded at the SAME cursorSeq), so
 * they agree on every seq by construction — the testable split-cursor invariant.
 * V1 caps the split at 2 lenses.
 */
import type { ProjectionState } from "../projections/types";
import type { LensId } from "./lens";
import { LensView } from "./LensView";

interface Props {
  left: LensId;
  right: LensId;
  state: ProjectionState;
  focusDecisionId: string | null;
  onFocusDecision: (id: string) => void;
}

export function SplitView({
  left,
  right,
  state,
  focusDecisionId,
  onFocusDecision,
}: Props) {
  return (
    <>
      <LensView
        lens={left}
        state={state}
        focusDecisionId={focusDecisionId}
        onFocusDecision={onFocusDecision}
      />
      <LensView
        lens={right}
        state={state}
        focusDecisionId={focusDecisionId}
        onFocusDecision={onFocusDecision}
      />
    </>
  );
}
