#!/usr/bin/env bash
# Hermes weekly cron — recalibrate the DES generic-baseline corpus. Deterministic; only moves on new exemplars.
set -euo pipefail
cd "$(dirname "$0")/../.."
"${PYTHON:-python3}" -m app_studio.deviate.hooks cron
