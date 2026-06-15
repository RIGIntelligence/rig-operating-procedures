const EMPTY_SOURCE_COUNTS = {
    deterministic_template: 0,
    ai_authored: 0,
    vetted_oss: 0,
    engine: 0,
};
export function foldStatus(events) {
    let runId = null;
    let archetype = null;
    let owner = null;
    let specHash = null;
    let status = "INITIALIZING";
    let currentNode = null;
    let currentGate = null;
    let tokens = 0;
    let usd = null;
    let stopped = false;
    let sealed = false;
    let detDecisions = 0;
    let totalDecisions = 0;
    let aiSlotsFilled = 0;
    let cacheHits = 0;
    let cacheTotal = 0;
    const sourceCounts = { ...EMPTY_SOURCE_COUNTS };
    for (const ev of events) {
        if (ev.source && ev.source in sourceCounts) {
            sourceCounts[ev.source] += 1;
        }
        switch (ev.kind) {
            case "run.start": {
                const p = ev.payload;
                runId = ev.run_id;
                archetype = p.archetype;
                owner = p.owner;
                specHash = p.spec_hash;
                status = "BUILDING";
                break;
            }
            case "run.status": {
                const p = ev.payload;
                status = p.status;
                currentNode = p.current_node;
                currentGate = p.current_gate;
                break;
            }
            case "run.cost": {
                const p = ev.payload;
                tokens = p.tokens;
                if (typeof p.usd === "number")
                    usd = p.usd;
                break;
            }
            case "run.stop":
                stopped = true;
                status = "HALTED";
                break;
            case "run.sealed":
                sealed = true;
                status = "SEALED";
                break;
            case "decision.emit": {
                const p = ev.payload;
                totalDecisions += 1;
                if (p.kind === "det")
                    detDecisions += 1;
                if (p.kind === "ai")
                    aiSlotsFilled += 1;
                break;
            }
            case "decision.cache": {
                const p = ev.payload;
                cacheTotal += 1;
                if (p.replayed)
                    cacheHits += 1;
                break;
            }
            default:
                break;
        }
        if (ev.run_id && !runId)
            runId = ev.run_id;
    }
    const deterministicPct = totalDecisions > 0
        ? Math.round((detDecisions / totalDecisions) * 1000) / 10
        : null;
    return {
        status: {
            runId,
            archetype,
            owner,
            status,
            currentNode,
            currentGate,
            deterministicPct,
            aiSlotsFilled,
            cacheHits,
            cacheTotal,
            tokens,
            usd,
            stopped,
            sealed,
            specHash,
        },
        sourceCounts,
    };
}
