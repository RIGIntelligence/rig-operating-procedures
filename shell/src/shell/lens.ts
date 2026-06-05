/** Lens identifiers + display labels (D6: 3 role-lenses over one event stream). */
export type LensId = "guided" | "mission" | "ide";

export const LENS_LABEL: Record<LensId, string> = {
  guided: "GUIDED-TRUST",
  mission: "MISSION-CONTROL",
  ide: "IDE-DENSE",
};

export const LENS_ORDER: LensId[] = ["guided", "mission", "ide"];
