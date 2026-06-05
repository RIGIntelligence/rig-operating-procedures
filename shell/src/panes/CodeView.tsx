/**
 * CodeView.tsx — the `code` projection rendered (06 §3.B).
 *
 * A lightweight, virtualization-friendly custom code view (FLAG-B fallback: no
 * Monaco, so the web app builds standalone and stays fast under Tauri WebKitGTK).
 * Streaming hunks with add/del gutters, per-hunk provenance pills, and the
 * disk-anchor badge (§2.4). The anchor law is enforced: a CLOSED file whose
 * renderer hash does not match the engine anchor shows a RED integrity alarm, NOT
 * the code — a shell that shows code it cannot anchor is lying.
 *
 * Per-hunk accept/reject buttons RENDER but are DISABLED (the spectator law made
 * visible — the Phase-2 steering socket). Shown only in IDE-Dense.
 */
import type { CodeFile, CodeProjection } from "../projections/types";

interface Props {
  code: CodeProjection;
  /** which file path to display (defaults to active). */
  path?: string | null;
  /** render the disabled per-hunk accept/reject controls (IDE-Dense only). */
  showHunkControls?: boolean;
  /** highlight lines authored by this decision (cross-projection focus). */
  focusDecisionId?: string | null;
  /** show the file tab strip. */
  showTabs?: boolean;
}

export function CodeView({
  code,
  path,
  showHunkControls = false,
  focusDecisionId = null,
  showTabs = true,
}: Props) {
  if (code.files.length === 0) {
    return (
      <div className="no-run">no code yet — waiting for node.code.* events</div>
    );
  }
  const activePath = path ?? code.activePath ?? code.files[0].path;
  const file =
    code.files.find((f) => f.path === activePath) ?? code.files[0];

  return (
    <div className="codeview">
      {showTabs && (
        <div className="tabstrip">
          {code.files.map((f) => (
            <div
              key={f.path}
              className={`tab ${f.path === file.path ? "on" : ""}`}
            >
              {basename(f.path)}
            </div>
          ))}
        </div>
      )}
      <div className="code-pathbar">
        {file.path.split("/").map((seg, i, arr) => (
          <span key={i} className={i === arr.length - 1 ? "cur" : ""}>
            {seg}
            {i < arr.length - 1 ? " / " : ""}
          </span>
        ))}
        <span className="spacer" />
        <span className="hunk-pill">{file.lang}</span>
      </div>

      {file.integrity === "mismatch" ? (
        <div className="integrity-alarm">
          ⚠ INTEGRITY ALARM — rendered buffer does NOT match the engine's
          disk anchor for {file.path}.
          <br />
          engine anchor: {short(file.anchor)} · renderer: {short(file.rendererHash)}
          <br />
          The shell refuses to display code it cannot anchor.
        </div>
      ) : (
        <div className="codewrap">
          <pre className="code">
            {file.lines.map((l, i) => (
              <Line
                key={i}
                op={l.op}
                line={l.line}
                text={l.text}
                tag={l.decisionId}
                focused={
                  focusDecisionId !== null && l.decisionId === focusDecisionId
                }
                showControls={showHunkControls}
              />
            ))}
          </pre>
        </div>
      )}

      <AnchorFoot file={file} />
    </div>
  );
}

function Line({
  op,
  line,
  text,
  tag,
  focused,
  showControls,
}: {
  op: "add" | "del" | "ctx";
  line: number;
  text: string;
  tag: string | null;
  focused: boolean;
  showControls: boolean;
}) {
  const sign = op === "add" ? "+" : op === "del" ? "-" : " ";
  return (
    <span className={`ln ${op} ${focused ? "focused" : ""}`}>
      <span className="gut">{line}</span>
      <span className="sign">{sign}</span>
      <span className="src">
        {text || " "}
        {tag && op === "add" ? <span className="hunk-pill">{tag}</span> : null}
        {showControls && op === "add" ? (
          <span
            className="hunk-controls"
            title="Spectator mode — accept/reject is replay-only"
          >
            <button disabled aria-disabled="true">
              accept
            </button>
            <button disabled aria-disabled="true">
              reject
            </button>
          </span>
        ) : null}
      </span>
    </span>
  );
}

function AnchorFoot({ file }: { file: CodeFile }) {
  const label =
    file.integrity === "verified"
      ? `disk-verified · ${short(file.anchor)}`
      : file.integrity === "mismatch"
        ? `INTEGRITY MISMATCH · ${short(file.anchor)}`
        : "streaming · not yet anchored";
  return (
    <div className="code-foot">
      <span className={`hash ${file.integrity}`}>
        {file.integrity === "verified"
          ? "✓ "
          : file.integrity === "mismatch"
            ? "✕ "
            : "● "}
        {label}
      </span>
    </div>
  );
}

function basename(path: string): string {
  return path.split("/").pop() ?? path;
}
function short(h: string | null): string {
  if (!h) return "—";
  const hex = h.replace("sha256:", "");
  return `sha256:${hex.slice(0, 8)}…`;
}
