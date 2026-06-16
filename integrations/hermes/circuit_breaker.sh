#!/usr/bin/env bash
# Hermes circuit_breaker hook — pre-integration gate. Exit 1 BLOCKS integration.
# Payload JSON: {"features": {...}, "tier": "client", "mode": "doctrine"}  OR  {"text": "...", ...}
set -euo pipefail
PAYLOAD="${1:?usage: circuit_breaker.sh payload.json}"
cd "$(dirname "$0")/../.."
OUT="$("${PYTHON:-python3}" -m app_studio.deviate.hooks circuit_breaker "$PAYLOAD")"
echo "$OUT"
"${PYTHON:-python3}" -c "import json,sys; d=json.loads(sys.argv[1]); sys.exit(1 if d.get('block') else 0)" "$OUT"
