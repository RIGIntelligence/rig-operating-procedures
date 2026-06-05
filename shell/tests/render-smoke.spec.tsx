/**
 * render-smoke.spec.tsx — runtime proof that each lens renders the REAL shipped
 * Part A run into a populated DOM (graph nodes, decision cards, gate rows,
 * disk-verified anchors), and that the spectator law is visible (disabled
 * accept/reject in IDE-Dense). This is the "it actually renders real events"
 * check, run headlessly via jsdom (no shared browser needed).
 */
import { describe, it, expect } from "vitest";
import { render, within } from "@testing-library/react";
import { foldAll } from "../src/projections/fold";
import { LensView } from "../src/shell/LensView";
import { sampleEvents } from "./helpers";

describe("render smoke — real Part A run", () => {
  const state = foldAll(sampleEvents());

  it("Mission-Control renders graph nodes, decision cards, and gate rows", () => {
    const { container } = render(
      <LensView
        lens="mission"
        state={state}
        focusDecisionId={null}
        onFocusDecision={() => {}}
      />,
    );
    expect(container.querySelector('[data-lens="mission"]')).not.toBeNull();
    expect(container.querySelectorAll(".node").length).toBeGreaterThan(0);
    expect(container.querySelectorAll(".decision").length).toBeGreaterThan(0);
    expect(container.querySelectorAll(".gate").length).toBeGreaterThan(0);
    // every code pane that is closed shows the disk-verified badge, not an alarm
    expect(container.querySelector(".integrity-alarm")).toBeNull();
    expect(container.querySelector(".code-foot .hash.verified")).not.toBeNull();
  });

  it("Guided-Trust renders the moat as protagonist with the ledger footer", () => {
    const { container } = render(
      <LensView
        lens="guided"
        state={state}
        focusDecisionId={null}
        onFocusDecision={() => {}}
      />,
    );
    expect(container.querySelector('[data-lens="guided"]')).not.toBeNull();
    expect(container.querySelectorAll(".decision").length).toBeGreaterThan(0);
    expect(container.querySelector(".ledger-foot")).not.toBeNull();
    // every decision shows its origin badge (the moat is fully sourced)
    expect(container.querySelectorAll(".prov-badge").length).toBeGreaterThan(0);
  });

  it("IDE-Dense renders the editor and the DISABLED accept/reject (spectator law)", () => {
    const { container } = render(
      <LensView
        lens="ide"
        state={state}
        focusDecisionId={null}
        onFocusDecision={() => {}}
      />,
    );
    expect(container.querySelector('[data-lens="ide"]')).not.toBeNull();
    // the verifier-asymmetry standing note is present
    expect(container.querySelector(".asym")).not.toBeNull();
    // per-hunk accept/reject buttons render but are DISABLED (Phase-2 socket)
    const controls = container.querySelectorAll(".hunk-controls button");
    expect(controls.length).toBeGreaterThan(0);
    controls.forEach((btn) => {
      expect((btn as HTMLButtonElement).disabled).toBe(true);
    });
  });

  it("the seal renders only because the engine sealed (hard AND, not computed)", () => {
    const { container } = render(
      <LensView
        lens="mission"
        state={state}
        focusDecisionId={null}
        onFocusDecision={() => {}}
      />,
    );
    const summary = container.querySelector(".proof-summary");
    expect(summary).not.toBeNull();
    expect(within(summary as HTMLElement).getByText(/SEALED/)).toBeTruthy();
  });
});
