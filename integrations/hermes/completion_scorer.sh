#!/usr/bin/env bash
# Hermes completion_scorer hook — scorecard on a completed artifact. Non-blocking (always exit 0).
set -euo pipefail
PAYLOAD="${1:?usage: completion_scorer.sh payload.json}"   # {"text": "...","tier":"client","mode":"doctrine"}
cd "$(dirname "$0")/../.."
"${PYTHON:-python3}" -m app_studio.deviate.hooks completion_scorer "$PAYLOAD"
