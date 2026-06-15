/// <reference types="vitest/config" />
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
// RIG App Studio — Visual Shell.
// The web app builds standalone with Vite (no Rust toolchain required to verify).
// When packaged by Tauri, the same dist/ is loaded into the desktop WebView.
export default defineConfig({
    plugins: [react()],
    // Relative base so the built bundle works both from a dev server and from
    // Tauri's `tauri://localhost` file-backed origin without rewrites.
    base: "./",
    build: {
        target: "es2021",
        outDir: "dist",
        sourcemap: false,
        // The shell is the TOOL, not generated output — it does not need the
        // byte-determinism guarantee, but it MUST build. Keep chunks lean.
        chunkSizeWarningLimit: 900,
    },
    test: {
        globals: true,
        environment: "jsdom",
        include: ["tests/**/*.spec.ts", "tests/**/*.spec.tsx"],
    },
});
