# RIG Repo Map — read this before touching git

**Why this exists:** there are **2 GitHub repos** but **3 local folders**, and the folder names
do *not* match the repo names. That mismatch is what made it feel like "the repos got messed up."
They aren't broken — they're just cross-named. This doc is the source of truth. Verified 2026-06-15.

---

## The 2 GitHub repos

| GitHub repo | Default branch | What it IS |
|-------------|----------------|------------|
| `rodgemd1-lgtm/rig-operating-procedures` | `main` | **OP surface** — the Python backend (`rig_ops`): six-component conformance, GraphRAG data/memory stack, ingestion, evolution loop, CLI + MCP. |
| `rodgemd1-lgtm/rig-app-studio` | `engine-v2` | **The generator engine** (`app_studio`) + the visual **`shell/`** frontend (`rig-app-studio-shell`). A dependency of OP. |

**Rule:** these stay SEPARATE. Engine (app_studio) and surface (rig_ops) were split 2026-06-14.
Do not recombine them.

---

## The 3 local folders (THIS is the confusing part)

| Local folder | Tracks repo | Branch | Holds | Status |
|--------------|-------------|--------|-------|--------|
| **`~/rig-ops`** | `rig-operating-procedures.git` | `main` | `rig_ops/` only (backend) | ✅ **SOURCE OF TRUTH for OP.** Clean. 67 tests green. Work here. |
| `~/rig-operating-procedures` | `rig-operating-procedures.git` | `packaging/public-release-v1` | `rig_ops/` + `app_studio/` + `shell/` | ⚠️ **FAT / MIXED checkout.** Despite its name, this is NOT the clean OP repo. It physically mixes both projects + has uncommitted app-studio `shell/` debris. Do not treat as OP truth. |
| `~/rig-app-studio` | `rig-app-studio.git` | (feature branches) | `app_studio/` + `shell/` | ✅ Source of truth for the **engine + frontend**. |

### The trap
- The folder **`~/rig-operating-procedures`** sounds like it should be the OP repo. **It is not.**
  The clean OP backend lives in **`~/rig-ops`**.
- The `shell/` frontend you'll see inside `~/rig-operating-procedures` is named
  `rig-app-studio-shell` and belongs to **rig-app-studio**, where it is already tracked.
  It is debris in the OP checkout, not the OP frontend.

---

## Quick "where do I work?" guide

| I want to... | Go to | Branch |
|--------------|-------|--------|
| Change OP backend (`rig_ops`, ingestion, CLI, conformance) | `~/rig-ops` | `main`, then feature branch + PR |
| Change the generator engine (`app_studio`) | `~/rig-app-studio` | `engine-v2` |
| Change the visual shell frontend | `~/rig-app-studio` | (its shell branch) |

## Push rules (per Mike's standing rule)
- Push verified commits to **feature branches** freely → open PR.
- `main` / default-branch pushes, force-push, branch deletion, deploy = **need explicit approval (Gate-D).**

## Known cleanup (not yet done — needs Mike's Gate-D approval)
- **Stale branches on `rig-operating-procedures.git`:** `feat/rig-operating-procedures`
  (107 old combined-mess commits), `feat/sentinel`, `mission/agentforge-1000x`. Candidates for
  deletion once confirmed nothing live depends on them.
- **The fat `~/rig-operating-procedures` checkout:** a proper teardown (evict app_studio/shell debris,
  or re-clone fresh from `main`) would remove the on-disk confusion entirely. Destructive → Gate-D.
