/**
 * LensSwitch.tsx — the flip-switch (06 §3.0). Selecting a lens re-folds the
 * current seq through that lens. State (cursorSeq, live/replay, decision focus)
 * is preserved across the switch — it is a parameter of the pure renderer, not
 * of any lens. Switching lens is a no-op against the engine (pure frontend).
 */
import { LENS_ORDER, LENS_LABEL, type LensId } from "./lens";

interface Props {
  active: LensId;
  onSelect: (lens: LensId) => void;
}

export function LensSwitch({ active, onSelect }: Props) {
  return (
    <div className="lens-switch" role="tablist" aria-label="Role lens">
      {LENS_ORDER.map((id) => (
        <button
          key={id}
          role="tab"
          aria-selected={id === active}
          className={id === active ? "on" : ""}
          onClick={() => onSelect(id)}
        >
          {LENS_LABEL[id]}
        </button>
      ))}
    </div>
  );
}
