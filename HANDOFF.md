# Session Handoff — RIG Operating Procedures

**Date**: 2026-06-10
**Branch**: `feat/rig-operating-procedures`
**Session Goal**: Expand static RAG corpus 15→67, sync to Supabase, fix test isolation bug, ship all tests green
**Status**: COMPLETE — 545/545 tests passing

---

## What Was Built This Session

### 1. Corpus Expansion: 15 → 67 Patterns
File: `app_studio/rag/corpus.py`

Expanded the static pattern floor from 15 to 67 patterns across:
- **20+ domains**: ecommerce, saas, crm, fintech, logistics, healthcare, education,
  realestate, restaurant, events, devops, marketing, fitness, travel, membership,
  survey, legal, iot, construction, auth, inventory
- **7 archetypes**: dashboard, kanban, datatable, settings, profile, login, wizard
- Distribution: 26 dashboard · 17 kanban · 17 datatable · 4 settings · 1 profile · 1 login · 1 wizard

### 2. Static Corpus → Supabase Sync
File: `app_studio/scrapers/writer.py`

New function `sync_static_corpus()`:
- Converts PATTERNS → PatternRecord objects with `source='static'`
- Synthetic URLs keyed on pattern id hash (satisfies unique constraint)
- Offline-safe: returns 0 when DB unavailable, no exceptions

### 3. CLI Updated
File: `app_studio/rigapp/cli.py`

- Default sources changed from `"recall,shadcn"` → `"recall,shadcn,static"`
- `corpus build --sources static` now fully supported
- `corpus status` reports `supabase_by_source.static`

Run it:
```bash
python3 -m app_studio.rigapp.cli corpus build --sources static
python3 -m app_studio.rigapp.cli corpus status
```

### 4. 2 New Tests
File: `tests/test_scrapers.py` → class `TestCorpusCLI`

- `test_build_static_offline` — validates CLI handles static source when DB is offline
- `test_sync_static_corpus_returns_int` — validates writer returns 0 when offline

### 5. Critical Test Isolation Bug Fixed
File: `tests/test_scrapers.py` → `test_build_recall_offline`

**Root cause**: The test was patching `app_studio.recall.sync.get_conn`. If `sync.py`
hadn't been imported yet, this patch triggered the module import WHILE `app_studio.db.get_conn`
was already mocked. The module then bound `get_conn` to the Mock. When the patch exited,
it "restored" to the Mock (not the real function), permanently contaminating
`test_sync_real_docs` in subsequent tests.

**Fix**: Removed both `patch("app_studio.db.get_conn")` and
`patch("app_studio.recall.sync.get_conn")` from the test. Only
`patch("app_studio.db.is_available", return_value=False)` is needed — the CLI short-circuits
to the offline branch without ever calling `sync_to_supabase()`.

---

## Supabase Corpus Status (verified)

```json
{
  "db_available": true,
  "static_corpus_patterns": 67,
  "supabase_rag_patterns": 125,
  "supabase_recall_vault": 25,
  "supabase_by_source": {
    "static": 67,
    "shadcn": 56
  }
}
```

---

## Files Changed

| File | What Changed |
|------|-------------|
| `app_studio/rag/corpus.py` | 15 → 67 patterns; 20+ domains; 7 archetypes |
| `app_studio/scrapers/writer.py` | Added `sync_static_corpus()` + updated `__all__` |
| `app_studio/rigapp/cli.py` | Default sources + static sync block + status iteration |
| `tests/test_scrapers.py` | Fixed isolation bug + 2 new test methods |
| `HANDOFF.md` | This file |
| `README.md` | Architecture diagram + corpus build instructions |

---

## Key Decisions

| Decision | Rationale | Reversible? |
|----------|-----------|-------------|
| `synthetic://static/{id}/{hash}` URL scheme | Deterministic, unique, satisfies DB constraint | Yes |
| Static included in default sources | Always-available floor; no internet needed | Yes |
| Remove sync.get_conn patch from offline test | Prevents import-time binding contamination | Yes |

---

## Next Session: Where to Pick Up

**Start with**: `python3 -m pytest --tb=short -q` (should be 545 green, ~140s)

**Highest-value next work**:
1. Wire `retriever.py` into `spec_lift.py` — live RAG enhancement on LLM-assisted builds
2. Add 30+ corpus patterns: b2b, nonprofit, marketplace, gaming, booking, billing, analytics archetypes
3. GitHub scraper source: scrape real component repos → `source='github'`
4. Vector embeddings on `rag_patterns` for semantic similarity (replace keyword-only search)
5. `corpus validate` CLI: check pattern quality, coverage gaps, keyword density

**Architecture reference**:
```
spec_text ──▶ spec_parser ──▶ RAG retrieval (retriever.py) ──▶ spec_lift.py ──▶ scaffold_generator ──▶ ...
                                      ↑
                              corpus.py (static floor: 67)
                              rag_patterns (Supabase: 125)
```
