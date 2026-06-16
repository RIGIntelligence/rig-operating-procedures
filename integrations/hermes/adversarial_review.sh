#!/usr/bin/env bash
# Hermes adversarial_review hook — independence (g11) + artifact survives engines. Exit 1 BLOCKS.
# Payload: {"features": {...}|"text":"...", "generator":"claude","verifier":"codex","reviewer":"hermes","tier":"published"}
set -euo pipefail
PAYLOAD="${1:?usage: adversarial_review.sh payload.json}"
cd "$(dirname "$0")/../.."
OUT="$("${PYTHON:-python3}" -m app_studio.deviate.hooks adversarial_review "$PAYLOAD")"
echo "$OUT"
"${PYTHON:-python3}" -c "import json,sys; d=json.loads(sys.argv[1]); sys.exit(1 if d.get('block') else 0)" "$OUT"
