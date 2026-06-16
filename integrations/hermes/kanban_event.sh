#!/usr/bin/env bash
# Hermes kanban_event hook — promote a skill candidate only if RIG-L >= 5. Exit 1 = do not promote.
set -euo pipefail
PAYLOAD="${1:?usage: kanban_event.sh payload.json}"   # {"features": {...}|"text":"..."}
cd "$(dirname "$0")/../.."
OUT="$("${PYTHON:-python3}" -m app_studio.deviate.hooks kanban_event "$PAYLOAD")"
echo "$OUT"
"${PYTHON:-python3}" -c "import json,sys; d=json.loads(sys.argv[1]); sys.exit(0 if d.get('promote') else 1)" "$OUT"
