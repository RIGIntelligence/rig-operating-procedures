import { jsx as _jsx } from "react/jsx-runtime";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./tokens/shared.css";
import "./tokens/mission.css";
import "./tokens/ide.css";
import "./tokens/guided.css";
import "./tokens/lenses.css";
const rootEl = document.getElementById("root");
if (!rootEl) {
    throw new Error("root element #root not found");
}
createRoot(rootEl).render(_jsx(StrictMode, { children: _jsx(App, {}) }));
