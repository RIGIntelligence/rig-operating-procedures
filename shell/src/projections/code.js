import { sha256Anchor } from "../log/sha256";
export function foldCode(events) {
    const order = [];
    const byPath = new Map();
    let activePath = null;
    for (const ev of events) {
        if (ev.kind === "node.code.open") {
            const p = ev.payload;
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
        }
        else if (ev.kind === "node.code.delta") {
            const p = ev.payload;
            const file = ensureFile(byPath, order, p.path);
            const decisionId = findDecisionForLine(events, p.path, p.line);
            const line = {
                line: p.line,
                op: p.op,
                text: p.hunk,
                decisionId,
            };
            byPath.set(p.path, { ...file, lines: [...file.lines, line] });
            activePath = p.path;
        }
        else if (ev.kind === "node.code.anchor") {
            const p = ev.payload;
            const file = ensureFile(byPath, order, p.path);
            byPath.set(p.path, {
                ...file,
                open: false,
                anchor: normalizeAnchor(p.sha256),
            });
        }
    }
    const files = order.map((path) => byPath.get(path));
    return { files, activePath };
}
/**
 * Apply the anchor law (EVENT-SCHEMA §4): for each CLOSED file, hash the
 * rendered buffer and set the integrity verdict. A pure second pass so the fold
 * stays simple and the verdict is testable in isolation. The buffer hashed is
 * the concatenation of the SURVIVING ("add" + "ctx") line text — what the
 * disk-written file actually contains; "del" lines are diff context, not bytes.
 */
export function verifyAnchors(code) {
    return {
        ...code,
        files: code.files.map((f) => {
            if (f.open || f.anchor === null)
                return f;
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
function ensureFile(byPath, order, path) {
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
function findDecisionForLine(events, _path, line) {
    for (const ev of events) {
        if (ev.kind === "decision.emit") {
            const p = ev.payload;
            if (p.lines && p.lines.includes(line))
                return p.decision_id;
        }
    }
    return null;
}
function normalizeAnchor(sha) {
    return sha.startsWith("sha256:") ? sha : `sha256:${sha}`;
}
function guessLang(path) {
    if (path.endsWith(".py"))
        return "python";
    if (path.endsWith(".ts") || path.endsWith(".tsx"))
        return "typescript";
    if (path.endsWith(".sql"))
        return "sql";
    if (path.endsWith(".json"))
        return "json";
    return "text";
}
