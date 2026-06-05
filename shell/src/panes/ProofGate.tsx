/**
 * ProofGate.tsx — the `proof` projection rendered (06 §3.C). The hard-AND gate.
 * One row per proof.check_*; each shows pass|running|queued and its REAL exit
 * code. The shell does not compute pass/fail — it renders the engine's verdict.
 * The seal goes green only on proof.packet_seal.
 */
import type { ProofProjection, GateRow } from "../projections/types";

const STAT_GLYPH: Record<string, string> = {
  pass: "✓",
  fail: "✕",
  error: "!",
  skip: "⊘",
  running: "",
  queued: "·",
};

export function ProofGate({ proof }: { proof: ProofProjection }) {
  if (proof.gates.length === 0) {
    return (
      <div className="no-run">no gates yet — waiting for proof.* events</div>
    );
  }
  const inProgress = proof.gates.some(
    (g) => g.state === "running" || g.state === "queued",
  );
  return (
    <div className="proof">
      <div className={`proof-summary ${proof.sealed ? "sealed" : ""}`}>
        <span className="big">
          {proof.passed}/{proof.total}
        </span>
        <div className="lbls">
          <div className="t">
            {proof.sealed
              ? "Gate: SEALED"
              : inProgress
                ? "Gate: IN PROGRESS"
                : "Gate: COMPLETE"}
          </div>
          <div className="s">"done" = every check PASS, hash-bound</div>
        </div>
        <div className="seal">
          <span className="hh">
            {proof.packetSha256 ? short(proof.packetSha256) : "unsealed"}
          </span>
          <span>{proof.sealed ? "sealed" : "not yet sealed"}</span>
        </div>
      </div>
      {proof.gates.map((g) => (
        <GateRowView key={g.gateId} gate={g} />
      ))}
    </div>
  );
}

function GateRowView({ gate }: { gate: GateRow }) {
  return (
    <div className={`gate ${gate.state}`}>
      <span className="cstat">{STAT_GLYPH[gate.state] ?? "·"}</span>
      <div>
        <div className="cname">{gate.label}</div>
        {gate.detail && <div className="csub">{gate.detail}</div>}
      </div>
      <div className="cexit">
        {gate.exitCode !== null ? (
          <>
            exit <b>{gate.exitCode}</b>
          </>
        ) : gate.state === "running" ? (
          "running…"
        ) : (
          "queued"
        )}
      </div>
    </div>
  );
}

function short(h: string): string {
  const hex = h.replace("sha256:", "");
  return `packet ${hex.slice(0, 7)}`;
}
