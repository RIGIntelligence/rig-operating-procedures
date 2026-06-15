"""rig-op-scorer — DES-score each completed Hermes response (RIG Operating Procedures).

Observer gateway hook: on agent:end, score the response text through the 40-engine Deviate System
(deterministic) and append the verdict to scores.jsonl. Generic/low-quality output (RIG-L < 3) is
flagged. Fire-and-forget: any error is swallowed so the agent is never affected.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import os

# Repo root for importing app_studio; resolved relative to this file
# (integrations/hermes/gateway-hook/handler.py) so the hook works from any clone.
# Override with $RIG_REPO if the hook lives outside the repo tree.
_REPO = os.environ.get("RIG_REPO", str(Path(__file__).resolve().parents[3]))
_LOG = Path.home() / ".hermes" / "hooks" / "rig-op-scorer" / "scores.jsonl"


def handle(event_type: str, context: dict, **kwargs):
    try:
        text = (context or {}).get("response") or ""
        if not isinstance(text, str) or len(text.split()) < 40:
            return  # too short to score meaningfully
        if _REPO not in sys.path:
            sys.path.insert(0, _REPO)
        from app_studio.deviate.score_text import score_text  # deterministic, no network
        r = score_text(text[:8000], mode="standard", tier="client")
        entry = {
            "ts": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sessionId": (context or {}).get("session_id"),
            "rigL": r["rigL"], "label": r["rigLLabel"], "status": r["status"],
            "flagged": r["rigL"] < 3.0,
        }
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        return  # never crash the agent
