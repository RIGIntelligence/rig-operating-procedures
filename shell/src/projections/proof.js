export function foldProof(events) {
    const order = [];
    const byId = new Map();
    let sealed = false;
    let packetSha256 = null;
    for (const ev of events) {
        if (ev.kind === "proof.check_start") {
            const p = ev.payload;
            if (!byId.has(p.gate_id))
                order.push(p.gate_id);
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
        }
        else if (ev.kind === "proof.check_result") {
            const p = ev.payload;
            if (!byId.has(p.gate_id))
                order.push(p.gate_id);
            // The shell renders the engine's status — it does not derive it.
            const state = p.status;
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
        }
        else if (ev.kind === "proof.packet_seal") {
            const p = ev.payload;
            sealed = true;
            packetSha256 = p.packet_sha256;
        }
    }
    const gates = order.map((id) => byId.get(id));
    const passed = gates.filter((g) => g.state === "pass").length;
    return {
        gates,
        passed,
        total: gates.length,
        sealed,
        packetSha256,
    };
}
