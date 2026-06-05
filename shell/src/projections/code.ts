/**
 * code.ts — the `code` projection (06 §3.B). Pure fold over node.code.* events.
 * Protagonist in IDE-Dense; calm single column in Guided-Trust; quadrant in
 * Mission-Control.
 *
 * Anchor law (EVENT-SCHEMA §4): node.code.open declares an empty file;
 * node.code.delta appends hunks; node.code.anchor closes with the disk hash. The
 * renderer hashes its own buffer and MUST match the anchor. Match → verified;
 * mismatch → integrity alarm (verifyAnchors() applies the verdict). The fold
 * itself does NOT hash (keeps it sync + pure); the verdict is applied as a
 * second pure pass so a tampered buffer surfaces as a mismatch, not as code.
 */
import type {
  RigEvent,
  NodeCodeOpenPayload,
  NodeCodeDeltaPayload,
  NodeCodeAnchorPayload,
} from "../log/types";
import type { CodeProjection, CodeFile, CodeLine } from "./types";
import { sha256Anchor } from "../log/sha256";

export function foldCode(events: RigEvent[]): CodeProjection {
  const order: string[] = [];
  const byPath = new Map<string, CodeFile>();
  let activePath: string | null = null;

  for (const ev of events) {
    if (ev.kind === "node.code.open") {
      const p = ev.payload as NodeCodeOpenPayload;
      if (!byPath.has(p.path)) {
        order.push(p.path);
        byPath.set(p.path, {
          path: p.path,
          lang: p.lang,
          lines: [],
          open: true,
          anchor: null,
          rendererHash: null,
          integrity: "streaming",
        });
      }
      activePath = p.path;
    } else if (ev.kind === "node.code.delta") {
      const p = ev.payload as NodeCodeDeltaPayload;
      const file = ensureFile(byPath, order, p.path);
      const decisionId = findDecisionForLine(events, p.path, p.line);
      const line: CodeLine = {
        line: p.line,
        op: p.op,
        text: p.hunk,
        decisionId,
      };
      byPath.set(p.path, { ...file, lines: [...file.lines, line] });
      activePath = p.path;
    } else if (ev.kind === "node.code.anchor") {
      const p = ev.payload as NodeCodeAnchorPayload;
      const file = ensureFile(byPath, order, p.path);
      byPath.set(p.path, {
        ...file,
        open: false,
        anchor: normalizeAnchor(p.sha256),
      });
    }
  }

  const files = order.map((path) => byPath.get(path)!);
  return { files, activePath };
}

/**
 * Apply the anchor law (EVENT-SCHEMA §4): for each CLOSED file, hash the
 * rendered buffer and set the integrity verdict. A pure second pass so the fold
 * stays simple and the verdict is testable in isolation. The buffer hashed is
 * the concatenation of the SURVIVING ("add" + "ctx") line text — what the
 * disk-written file actually contains; "del" lines are diff context, not bytes.
 */
export function verifyAnchors(code: CodeProjection): CodeProjection {
  return {
    ...code,
    files: code.files.map((f) => {
      if (f.open || f.anchor === null) return f;
      const buffer = f.lines
        .filter((l) => l.op !== "del")
        .map((l) => l.text)
        .join("\n");
      const rendererHash = sha256Anchor(buffer);
      const integrity = rendererHash === f.anchor ? "verified" : "mismatch";
      return { ...f, rendererHash, integrity };
    }),
  };
}

function ensureFile(
  byPath: Map<string, CodeFile>,
  order: string[],
  path: string,
): CodeFile {
  let file = byPath.get(path);
  if (!file) {
    order.push(path);
    file = {
      path,
      lang: guessLang(path),
      lines: [],
      open: true,
      anchor: null,
      rendererHash: null,
      integrity: "streaming",
    };
    byPath.set(path, file);
  }
  return file;
}

function findDecisionForLine(
  events: RigEvent[],
  _path: string,
  line: number,
): string | null {
  for (const ev of events) {
    if (ev.kind === "decision.emit") {
      const p = ev.payload as { decision_id: string; lines?: number[] };
      if (p.lines && p.lines.includes(line)) return p.decision_id;
    }
  }
  return null;
}

function normalizeAnchor(sha: string): string {
  return sha.startsWith("sha256:") ? sha : `sha256:${sha}`;
}

function guessLang(path: string): string {
  if (path.endsWith(".py")) return "python";
  if (path.endsWith(".ts") || path.endsWith(".tsx")) return "typescript";
  if (path.endsWith(".sql")) return "sql";
  if (path.endsWith(".json")) return "json";
  return "text";
}
