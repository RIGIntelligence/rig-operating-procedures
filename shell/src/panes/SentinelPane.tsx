/**
 * SentinelPane.tsx — the Sentinel continuous-QA proof engine, rendered as a
 * standalone shell pane. Unlike the three role-lenses (which fold ONE replayed
 * event log), Sentinel reads a separate live source: the `sentinel_run_history`
 * table in Supabase (append-only episodic memory of QA runs).
 *
 * The Supabase project does not exist yet — it is provisioned later via Gate-D.
 * So this pane degrades by design: with no VITE_SUPABASE_URL / _ANON_KEY it
 * renders a clear "not connected" state and issues no request. Loading and error
 * states are explicit. The shell never fabricates a verdict — it renders the
 * engine's recorded verdict, exactly like ProofGate renders the engine's gates.
 *
 * Verdict colour mapping uses existing lens tokens:
 *   met → --green (positive) · not_met → --red (negative) · blocked → --amber.
 * A guard_violations count > 0 is a hard fail and is highlighted in --red.
 */
import { useEffect, useState } from "react";
import {
  fetchSentinelRuns,
  readSentinelConfig,
  type SentinelRun,
  type SentinelRunsResult,
  type SentinelVerdict,
} from "./sentinelClient";
import "./sentinel.css";

/** Verdict → status colour class (positive / negative / warning). */
const VERDICT_TONE: Record<SentinelVerdict, "g" | "r" | "a"> = {
  met: "g",
  not_met: "r",
  blocked: "a",
};

const VERDICT_LABEL: Record<SentinelVerdict, string> = {
  met: "MET",
  not_met: "NOT MET",
  blocked: "BLOCKED",
};

type LoadState =
  | { phase: "idle" }
  | { phase: "not_configured" }
  | { phase: "loading" }
  | { phase: "loaded"; runs: SentinelRun[] }
  | { phase: "error"; message: string };

export function SentinelPane() {
  const [state, setState] = useState<LoadState>({ phase: "idle" });

  useEffect(() => {
    const config = readSentinelConfig();
    if (!config.configured) {
      setState({ phase: "not_configured" });
      return;
    }

    const controller = new AbortController();
    setState({ phase: "loading" });
    fetchSentinelRuns(25, controller.signal).then((result: SentinelRunsResult) => {
      if (controller.signal.aborted) return;
      if (result.status === "not_configured") {
        setState({ phase: "not_configured" });
      } else if (result.status === "error") {
        setState({ phase: "error", message: result.message });
      } else {
        setState({ phase: "loaded", runs: result.runs });
      }
    });

    return () => controller.abort();
  }, []);

  return (
    <section className="pane sentinel-pane" data-lens="mission">
      <div className="pane-hd">
        <h2>Sentinel · Continuous QA</h2>
        <span className="meta">sentinel_run_history · live</span>
        <span className="spacer" />
        <span className="tag">proof, not assertion</span>
      </div>
      <div className="pane-body">
        <SentinelBody state={state} />
      </div>
    </section>
  );
}

function SentinelBody({ state }: { state: LoadState }) {
  switch (state.phase) {
    case "idle":
    case "loading":
      return (
        <div className="no-run sentinel-loading">
          <span className="sentinel-spinner" /> reading Sentinel QA runs…
        </div>
      );
    case "not_configured":
      return (
        <div className="no-run">
          Sentinel not yet connected
          <br />
          set <code>VITE_SUPABASE_URL</code> /{" "}
          <code>VITE_SUPABASE_ANON_KEY</code> to attach the QA proof feed
        </div>
      );
    case "error":
      return (
        <div className="no-run sentinel-error">
          could not reach Sentinel
          <br />
          <span className="sentinel-error-detail">{state.message}</span>
        </div>
      );
    case "loaded":
      if (state.runs.length === 0) {
        return (
          <div className="no-run">
            connected — no QA runs recorded yet
            <br />
            Sentinel writes a row per run to sentinel_run_history
          </div>
        );
      }
      return <SentinelRuns runs={state.runs} />;
    default: {
      // exhaustiveness guard — an unhandled phase is a hard bug, not a blank pane.
      const _never: never = state;
      throw new Error(`unknown sentinel phase: ${String(_never)}`);
    }
  }
}

function SentinelRuns({ runs }: { runs: SentinelRun[] }) {
  return (
    <div className="sentinel">
      <SentinelHeadline runs={runs} />
      <div className="sentinel-table" role="table" aria-label="Sentinel QA runs">
        <div className="sentinel-row sentinel-head" role="row">
          <span role="columnheader">target</span>
          <span role="columnheader">verdict</span>
          <span role="columnheader" className="num">iter</span>
          <span role="columnheader" className="num">bugs</span>
          <span role="columnheader" className="num">healed</span>
          <span role="columnheader" className="num">guard</span>
          <span role="columnheader">proof</span>
        </div>
        {runs.map((run) => (
          <SentinelRunRow key={run.run_id} run={run} />
        ))}
      </div>
    </div>
  );
}

function SentinelHeadline({ runs }: { runs: SentinelRun[] }) {
  const latest = runs[0];
  const metCount = runs.filter((r) => r.verdict === "met").length;
  const latestVerdict = latest?.verdict ?? null;
  const ledTone = latestVerdict ? VERDICT_TONE[latestVerdict] : "idle";

  return (
    <div className="statusstrip sentinel-headline">
      <div className="stat">
        <span className={`led ${ledTone}`} />
        <span className="lbl">LATEST</span>
        <Verdict verdict={latestVerdict} />
      </div>
      <div className="stat">
        <span className="lbl">TARGET</span>
        <span className="val">{latest?.target ?? "—"}</span>
      </div>
      <div className="stat">
        <span className="lbl">MET</span>
        <span className="val g">
          {metCount}/{runs.length}
        </span>
      </div>
      <div className="stat">
        <span className="lbl">RUNS</span>
        <span className="val">{runs.length}</span>
      </div>
    </div>
  );
}

function SentinelRunRow({ run }: { run: SentinelRun }) {
  const guardViolated = (run.guard_violations ?? 0) > 0;
  return (
    <div
      className={`sentinel-row${guardViolated ? " guard-violated" : ""}`}
      role="row"
    >
      <span className="target" role="cell" title={run.run_id}>
        {run.target}
      </span>
      <span role="cell">
        <Verdict verdict={run.verdict} />
      </span>
      <span className="num" role="cell">
        {fmt(run.iterations)}
      </span>
      <span className="num" role="cell">
        {fmt(run.bugs_confirmed)}
      </span>
      <span className="num" role="cell">
        {fmt(run.flakes_healed)}
      </span>
      <span
        className={`num guard${guardViolated ? " hard-fail" : ""}`}
        role="cell"
        title={guardViolated ? "guard violation — hard fail" : undefined}
      >
        {fmt(run.guard_violations)}
      </span>
      <span role="cell">
        {run.proof_packet_sha256 ? (
          <span
            className="proof-badge sealed"
            title={run.proof_packet_sha256}
          >
            ✓ proof sealed
          </span>
        ) : (
          <span className="proof-badge unsealed">unsealed</span>
        )}
      </span>
    </div>
  );
}

function Verdict({ verdict }: { verdict: SentinelVerdict | null }) {
  if (!verdict) {
    return <span className="verdict idle">—</span>;
  }
  return (
    <span className={`verdict ${VERDICT_TONE[verdict]}`}>
      {VERDICT_LABEL[verdict]}
    </span>
  );
}

/** PostgREST returns null for unpopulated numeric columns — render an em-dash. */
function fmt(n: number | null): string {
  return n === null || n === undefined ? "—" : String(n);
}
