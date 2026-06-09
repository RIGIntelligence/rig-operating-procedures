"""spec_eval.py — KPI #3 instrument: spec-comprehension evaluation.

Runs the deterministic spec parser (and optionally the AI lift) against the 25-spec
eval set (eval_set.json), scores page recall and integration recall, and writes a
report to artifacts/spec_eval_report.json.

Usage (deterministic tier only):
    python3 -m app_studio.eval.spec_eval

Usage (deterministic + AI lift, requires ANTHROPIC_API_KEY):
    python3 -m app_studio.eval.spec_eval --ai

The KPI #3 target for the AI tier is ≥ 90% page recall across all specs.
The deterministic tier's recall is reported honestly regardless of the target.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

_EVAL_SET = Path(__file__).with_name("eval_set.json")


def _load_eval_set() -> list[dict]:
    return json.loads(_EVAL_SET.read_text(encoding="utf-8"))


def _normalize(name: str) -> str:
    """Normalize a component name for fuzzy matching (lowercase, strip non-alpha)."""
    import re
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _page_recall(actual_names: list[str], expected_names: list[str]) -> float:
    """Fraction of expected page names that appear (fuzzy) in actual names."""
    if not expected_names:
        return 1.0
    norm_actual = [_normalize(n) for n in actual_names]
    hits = sum(1 for e in expected_names if _normalize(e) in norm_actual)
    return hits / len(expected_names)


def _integration_recall(actual: dict, entry: dict) -> float:
    """1.0 if all expected integration flags match; 0.0 otherwise."""
    fields = [("has_auth", "expected_has_auth"), ("has_stripe", "expected_has_stripe"),
              ("has_supabase", "expected_has_supabase")]
    hits = sum(1 for af, ef in fields if actual.get(af, False) == entry.get(ef, False))
    return hits / len(fields)


def _generate_spec(spec_text: str, ai_lift: bool) -> dict | None:
    """Generate a spec and return the output payload dict, or None on error."""
    from ..studio import AppStudio
    studio = AppStudio()
    with tempfile.TemporaryDirectory() as tmp:
        payload = {"spec_text": spec_text, "target_dir": tmp + "/app", "run_npm": False}
        if ai_lift:
            payload["ai_lift"] = True
        result = studio.run(payload)
        out = studio.to_dict(result)
        if out.get("status") != "ok":
            return None
        return out.get("payload") or {}


def run_eval(ai_lift: bool = False) -> dict:
    """Run the evaluation and return the report dict."""
    eval_set = _load_eval_set()
    results = []

    for entry in eval_set:
        payload = _generate_spec(entry["spec"], ai_lift)
        if payload is None:
            results.append({
                "id": entry["id"],
                "error": "generation_failed",
                "page_recall": 0.0,
                "integration_recall": 0.0,
            })
            continue

        spec_out = payload.get("spec", {})
        actual_page_names = [p.get("component_name", p.get("name", ""))
                             for p in spec_out.get("pages", [])]
        pr = _page_recall(actual_page_names, entry["expected_pages"])
        ir = _integration_recall(spec_out, entry)

        results.append({
            "id": entry["id"],
            "page_recall": round(pr, 3),
            "integration_recall": round(ir, 3),
            "actual_pages": actual_page_names,
            "expected_pages": entry["expected_pages"],
            "actual_has_auth": spec_out.get("has_auth", False),
            "actual_has_stripe": spec_out.get("has_stripe", False),
            "actual_has_supabase": spec_out.get("has_supabase", False),
        })

    total = len(results)
    avg_pr = sum(r["page_recall"] for r in results) / total if total else 0.0
    avg_ir = sum(r["integration_recall"] for r in results) / total if total else 0.0

    target_pr = 0.90
    tier = "ai" if ai_lift else "deterministic"
    target_met = avg_pr >= target_pr if ai_lift else None  # target only measured for AI tier

    report = {
        "tier": tier,
        "total_specs": total,
        "avg_page_recall": round(avg_pr, 4),
        "avg_integration_recall": round(avg_ir, 4),
        "kpi3_target": target_pr,
        "kpi3_target_met": target_met,
        "note": (
            f"KPI #3 target (≥{target_pr:.0%} page recall) {'MET' if target_met else 'NOT MET'}"
            if ai_lift
            else f"Deterministic tier: {avg_pr:.1%} page recall (KPI target applies to AI tier)"
        ),
        "results": results,
    }
    return report


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        prog="spec_eval",
        description="KPI #3 spec-comprehension eval (25 specs).",
    )
    parser.add_argument("--ai", action="store_true", help="Enable AI lift tier.")
    parser.add_argument(
        "--out", default="artifacts/spec_eval_report.json",
        help="Output path for the report JSON (default: artifacts/spec_eval_report.json).",
    )
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    report = run_eval(ai_lift=args.ai)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
