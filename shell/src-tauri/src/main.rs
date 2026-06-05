// RIG App Studio — Visual Shell (Tauri desktop wrapper).
//
// V1 = spectator + deterministic replay. The shell has exactly TWO write-paths
// to the engine (06 §1.3): READ a recorded events.jsonl, and STOP a live run
// (a control signal, not an edit). Both are exposed as Tauri commands below.
//
// This crate is OPTIONAL packaging. `npm run build` builds the web app with Vite
// alone — the Rust toolchain is NOT required to verify the shell.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::fs;

/// Read a recorded event log from disk (read-only). The shell decodes + folds it
/// the same way it does a fetched fixture — one decoder, two sources, no divergence.
#[tauri::command]
fn read_event_log(path: String) -> Result<String, String> {
    fs::read_to_string(&path).map_err(|e| format!("failed to read {path}: {e}"))
}

/// Request the engine to halt a live run. This is a control-plane SIGNAL — it does
/// not edit the run, branch it, or steer it. The engine is the actor; the shell
/// only requests. In V1 the engine integration is out of scope, so this records
/// the intent and returns; wiring it to the Python engine IPC is Part A's job.
#[tauri::command]
fn stop_run(run_id: String) -> Result<String, String> {
    // No free-form steering, ever (V1). Halting is not steering.
    Ok(format!("stop requested for run {run_id} (control signal)"))
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![read_event_log, stop_run])
        .run(tauri::generate_context!())
        .expect("error while running RIG App Studio shell");
}
