# FREEZE — D3-RIG-APP-STUDIO-V1

## Phase 1 — Freeze Snapshot

### Current Branch
```bash
# Determine via git status in services/studios/app/
```

### Current Commit
```bash
git -C services/studios/app/ rev-parse HEAD
```

### Current Files
```
services/studios/app/
├── __init__.py
├── agents/
│   ├── __init__.py
│   ├── component_emitter.py
│   ├── deploy_advisor.py
│   ├── readme_writer.py
│   ├── route_builder.py
│   ├── scaffold_generator.py
│   └── spec_parser.py
├── data/
├── paperclip_route.py
├── smoke.py
├── studio.py
└── templates/
    └── (8 templates)
```

### Known Working Commands
```bash
# Run smoke test
cd services/studios/app/ && python smoke.py

# Run studio directly
python -c "from services.studios.app.studio import AppStudio; AppStudio().run({'spec_text': 'test app'})"
```

### Known Broken Commands
```bash
# None documented — studio.py has issues with essence action logging but doesn't crash
```

### Current Agents
1. `spec_parser` — parses natural language to structured spec
2. `scaffold_generator` — creates project skeleton
3. `component_emitter` — emits React components
4. `route_builder` — emits routing code
5. `deploy_advisor` — generates deploy documentation
6. `readme_writer` — generates README

### Current Workflow
None — pipeline is direct Python function calls in `studio.py`

### Current External Actions
- File system writes (all agents)
- Optional: subprocess for npm/vite

### Rollback Command
```bash
# If retrofit branch is corrupted, return to prior state:
git checkout <pre-retrofit-commit>
git branch -D retrofit/app-hardening  # cleanup failed branch
```