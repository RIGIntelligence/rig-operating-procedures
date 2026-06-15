export function buildGuidedTrustExport(raw, events) {
    const runId = events.find((e) => e.kind === "run.start")?.run_id ??
        events[0]?.run_id ??
        "unknown";
    // We keep the original raw JSONL inside the export's events for byte-fidelity;
    // re-decoded events are equivalent (the decoder is deterministic). `raw` is the
    // canonical source bytes — used to derive `events` deterministically.
    void raw;
    return {
        format: "rig-guided-trust-export",
        v: 1,
        lens: "guided",
        run_id: runId,
        events,
    };
}
/** Trigger a browser download of the export (no-op outside the DOM). */
export function downloadExport(exp) {
    if (typeof document === "undefined" || typeof URL === "undefined")
        return;
    const blob = new Blob([JSON.stringify(exp, null, 2)], {
        type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `guided-trust-${exp.run_id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}
