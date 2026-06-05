/**
 * LensView.tsx — the single dispatcher that renders the chosen lens over the
 * shared ProjectionState. Switching lens is a PURE re-render of the SAME state
 * (06 §3.0 / EVENT-SCHEMA §8 lens-purity): no re-read, no re-request, no
 * re-fold from a second source.
 */
import type { ProjectionState } from "../projections/types";
import type { LensId } from "./lens";
import { GuidedTrust } from "../lenses/GuidedTrust";
import { MissionControl } from "../lenses/MissionControl";
import { IdeDense } from "../lenses/IdeDense";

interface Props {
  lens: LensId;
  state: ProjectionState;
  focusDecisionId: string | null;
  onFocusDecision: (id: string) => void;
}

export function LensView({
  lens,
  state,
  focusDecisionId,
  onFocusDecision,
}: Props) {
  const shared = { state, focusDecisionId, onFocusDecision };
  switch (lens) {
    case "guided":
      return <GuidedTrust {...shared} />;
    case "mission":
      return <MissionControl {...shared} />;
    case "ide":
      return <IdeDense {...shared} />;
    default: {
      // exhaustiveness guard — an unhandled lens is a hard bug, not a blank pane.
      const _never: never = lens;
      throw new Error(`unknown lens: ${String(_never)}`);
    }
  }
}
