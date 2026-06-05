/**
 * proof.ts — the `proof` projection (06 §3.C). Pure fold over proof.* events.
 *
 * The shell does NOT compute pass/fail — it renders the engine's verdict
 * (`status` from the carried GateResult). "done" is the hard AND: the seal row
 * greens only on proof.packet_seal, which the engine emits only when EVERY prior
 * check passed. A skip/error on any blocking gate is a hard fail rendered red.
 * No event upgrades a deterministic fail (the verifier asymmetry is in the data).
 */
import type {
  RigEvent,
  ProofCheckStartPayload,
  ProofCheckResultPayload,
  ProofPacketSealPayload,
} from "../log/types";
import type { ProofProjection, GateRow, GateRowState } from "./types";

export function foldProof(events: RigEvent[]): ProofProjection {
  const order: string[] = [];
  const byId = new Map<string, GateRow>();
  let sealed = false;
  let packetSha256: string | null = null;

  for (const ev of events) {
    if (ev.kind === "proof.check_start") {
      const p = ev.payload as ProofCheckStartPayload;
      if (!byId.has(p.gate_id)) order.push(p.gate_id);
      const prev = byId.get(p.gate_id);
      byId.set(p.gate_id, {
        gateId: p.gate_id,
        label: p.label ?? prev?.label ?? p.gate_id,
        detail: prev?.detail ?? "",
        state: prev && prev.state !== "queued" ? prev.state : "running",
        exitCode: prev?.exitCode ?? null,
        blocking: prev?.blocking ?? true,
        boundTo: prev?.boundTo ?? null,
        tool: prev?.tool ?? null,
      });
    } else if (ev.kind === "proof.check_result") {
      const p = ev.payload as ProofCheckResultPayload;
      if (!byId.has(p.gate_id)) order.push(p.gate_id);
      // The shell renders the engine's status — it does not derive it.
      const state: GateRowState = p.status;
      byId.set(p.gate_id, {
        gateId: p.gate_id,
        label: p.label ?? byId.get(p.gate_id)?.label ?? p.gate_id,
        detail: p.detail ?? byId.get(p.gate_id)?.detail ?? "",
        state,
        exitCode: p.exit_code,
        blocking: p.blocking ?? true,
        boundTo: p.bound_to ?? null,
        tool: p.tool ? `${p.tool.name} ${p.tool.version}` : null,
      });
    } else if (ev.kind === "proof.packet_seal") {
      const p = ev.payload as ProofPacketSealPayload;
      sealed = true;
      packetSha256 = p.packet_sha256;
    }
  }

  const gates = order.map((id) => byId.get(id)!);
  const passed = gates.filter((g) => g.state === "pass").length;
  return {
    gates,
    passed,
    total: gates.length,
    sealed,
    packetSha256,
  };
}
