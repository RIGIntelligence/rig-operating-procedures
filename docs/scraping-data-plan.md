# RIG App Studio — Scraping & Data Plan

To move App Studio from "correct but generic scaffolds" to "designed, shippable apps,"
the component_emitter and scaffold_generator need a corpus of real, high-quality UI to
ground generation in. This is the data layer for that.

## How much data

| Tier | Contents | Raw size | Curated size | Refresh |
|---|---|---|---|---|
| Component corpus | Real TSX/JSX components from high-star OSS | 1–2 GB | 150–300 MB | monthly |
| Design systems | Token sets (color/type/space/radius) from public DS | < 50 MB | < 10 MB | quarterly |
| Pattern library | Page archetypes (dashboard, kanban, checkout, settings) | ~200–500 MB | ~50–100 MB | monthly |
| Starter repos | Vetted Vite/Next starters for dep + config patterns | ~500 MB | ~50 MB | quarterly |

**Bottom line:** ~2–3 GB raw, curated working set ~250–450 MB. Local-only; no cloud needed.

## Where to scrape (named sources)

| Source | What | Access | Notes |
|---|---|---|---|
| **GitHub code search** (`gh search code`) | High-star React/TSX components by pattern | gh CLI / API (`GITHUB_TOKEN`) | Filter by stars + license; the primary corpus. |
| **shadcn/ui registry** | Canonical accessible component source | Public registry JSON | Gold-standard primitives → component_emitter base. |
| **Tailwind UI / Headless UI patterns** | Layout + interaction patterns | Public docs / OSS mirrors | Pattern library seed. |
| **Radix / Material / Open Props** | Design tokens + a11y semantics | Public | Token extractor source. |
| **Vite / Next starter templates** | Dep sets + config conventions | GitHub | scaffold_generator dep-mapping ground truth. |

## Agents (collectors)

| Agent | Job | Output → |
|---|---|---|
| `component-corpus-scraper` | `gh search code` for licensed high-star components by archetype; dedupe; store TSX + metadata | curated corpus (JSONL index) |
| `design-token-extractor` | Pull token sets from public design systems → normalized token schema | `design.md` token packs |
| `pattern-miner` | Cluster components into page archetypes (dashboard/kanban/checkout/…) | pattern library |
| `starter-analyzer` | Diff vetted starters → minimal dep + config map per integration | scaffold_generator dep tables |

## Applications (consumers)

- **component_emitter** — retrieval-augmented: for a page archetype, retrieve the closest corpus components + tokens and emit a *designed* component (vs today's stub).
- **scaffold_generator** — uses the starter-analyzer dep map to add only the deps an integration truly needs.
- **deploy_advisor** — uses starter metadata to match the right deploy target.
- **AI lift (Intent Architect)** — grounds page/pattern inference in real archetypes seen in the corpus.

## Guardrails
- **License hygiene is mandatory:** only ingest permissively-licensed (MIT/Apache/BSD) code; record license per item; never emit GPL-derived code into a client scaffold.
- Every scrape is an **external fetch → approval-gated** + cached for reproducibility.
- `GITHUB_TOKEN` via `.env` only; respect API rate limits.
- Strip any secrets/identifiers from scraped code before storing (reuse the opensource-sanitizer patterns).
