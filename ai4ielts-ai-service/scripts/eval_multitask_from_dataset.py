"""
Evaluate scoring API against ground-truth labels from the multitask training CSV.
Reads one or more rows from multitask_overall_criteria_from_source.csv, calls
POST /api/v1/score, and compares predicted vs ground-truth scores.

Usage:
  python scripts/eval_multitask_from_dataset.py [--base-url URL] [--row N] [--num N] [--csv PATH]
  Default: base_url=http://127.0.0.1:8001, row=0 (first data row), csv=.../multitask_overall_criteria_from_source.csv
"""
import argparse
import csv
import json
import os
import sys
import urllib.request
from typing import Any, Dict, List, Optional

# CSV columns: text, topic, overall_score, task_response, coherence_cohesion, lexical_resource, grammatical_range
CSV_COLS = [
    "text",
    "topic",
    "overall_score",
    "task_response",
    "coherence_cohesion",
    "lexical_resource",
    "grammatical_range",
]


def load_rows(csv_path: str, row_index: int = 0, num_rows: int = 1) -> List[Dict[str, Any]]:
    """Load one or more data rows from the multitask CSV. Handles quoted multiline fields."""
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_rows = list(reader)
    end = min(row_index + num_rows, len(all_rows))
    rows = []
    for i in range(row_index, end):
        r = all_rows[i].copy()
        for k in [
            "overall_score",
            "task_response",
            "coherence_cohesion",
            "lexical_resource",
            "grammatical_range",
        ]:
            try:
                val = r.get(k, "")
                r[k] = float(str(val).strip()) if val not in (None, "") else None
            except (ValueError, TypeError):
                r[k] = None
        rows.append(r)
    return rows


def score_via_api(base_url: str, essay_text: str, topic_text: str) -> Optional[Dict]:
    """POST /api/v1/score and return the JSON response (data only if wrapped)."""
    payload = {"essay_text": essay_text, "topic_text": topic_text, "topic_id": 1}
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/api/v1/score",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.loads(r.read().decode())
        if isinstance(data, dict) and "data" in data and "overall_band" in data.get("data", {}):
            return data["data"]
        if isinstance(data, dict) and "overall_band" in data:
            return data
        return data
    except Exception as e:
        print(f"API error: {e}", file=sys.stderr)
        return None


def get_deltas(gt: Dict[str, Any], pred: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Return dict of (pred - gt) for overall, TR, CC, LR, GRA. None if missing."""
    scores = pred.get("scores") or {}
    out = {}
    pairs = [
        ("overall", gt.get("overall_score"), pred.get("overall_band")),
        ("task_response", gt.get("task_response"), scores.get("task_response")),
        ("coherence_cohesion", gt.get("coherence_cohesion"), scores.get("coherence_cohesion")),
        ("lexical_resource", gt.get("lexical_resource"), scores.get("lexical_resource")),
        ("grammatical_range", gt.get("grammatical_range"), scores.get("grammatical_range_accuracy")),
    ]
    for name, a, b in pairs:
        if a is not None and b is not None:
            out[name] = float(b) - float(a)
        else:
            out[name] = None
    return out


def compare(
    gt: Dict[str, Any],
    pred: Dict[str, Any],
) -> None:
    """Print ground truth vs predicted and deltas."""
    scores = pred.get("scores") or {}
    gt_overall = gt.get("overall_score")
    pred_overall = pred.get("overall_band")
    tr_gt = gt.get("task_response")
    cc_gt = gt.get("coherence_cohesion")
    lr_gt = gt.get("lexical_resource")
    gra_gt = gt.get("grammatical_range")
    tr_pred = scores.get("task_response")
    cc_pred = scores.get("coherence_cohesion")
    lr_pred = scores.get("lexical_resource")
    gra_pred = scores.get("grammatical_range_accuracy")

    def delta(a: Optional[float], b: Optional[float]) -> str:
        if a is None or b is None:
            return "?"
        d = b - a
        return f"{d:+.1f}"

    print("  Score          Ground truth   Predicted   Delta")
    print("  " + "-" * 50)
    print(f"  overall        {gt_overall}             {pred_overall}          {delta(gt_overall, pred_overall)}")
    print(f"  task_response  {tr_gt}             {tr_pred}          {delta(tr_gt, tr_pred)}")
    print(f"  coherence_cohesion {cc_gt}             {cc_pred}          {delta(cc_gt, cc_pred)}")
    print(f"  lexical_resource  {lr_gt}             {lr_pred}          {delta(lr_gt, lr_pred)}")
    print(f"  grammatical_range {gra_gt}             {gra_pred}          {delta(gra_gt, gra_pred)}")
    print()

    # Brief verdict
    mismatches = []
    if gt_overall is not None and pred_overall is not None and gt_overall != pred_overall:
        mismatches.append(f"overall {gt_overall} vs {pred_overall}")
    if tr_gt is not None and tr_pred is not None and tr_gt != tr_pred:
        mismatches.append(f"TR {tr_gt} vs {tr_pred}")
    if cc_gt is not None and cc_pred is not None and cc_gt != cc_pred:
        mismatches.append(f"CC {cc_gt} vs {cc_pred}")
    if lr_gt is not None and lr_pred is not None and lr_gt != lr_pred:
        mismatches.append(f"LR {lr_gt} vs {lr_pred}")
    if gra_gt is not None and gra_pred is not None and gra_gt != gra_pred:
        mismatches.append(f"GRA {gra_gt} vs {gra_pred}")
    if mismatches:
        print("  Mismatches: " + "; ".join(mismatches))
    else:
        print("  Match: predicted scores equal to ground truth.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate score API against multitask CSV ground truth")
    ap.add_argument(
        "--base-url",
        default=os.getenv("AI_SERVICE_URL", "http://127.0.0.1:8001"),
        help="AI service base URL",
    )
    ap.add_argument("--row", type=int, default=0, help="First row index (0-based)")
    ap.add_argument("--num", type=int, default=1, help="Number of rows to evaluate")
    ap.add_argument(
        "--csv",
        default=None,
        help="Path to multitask CSV (default: data/datasets/.../multitask_overall_criteria_from_source.csv)",
    )
    ap.add_argument(
        "--summary",
        action="store_true",
        help="Only print summary stats (MAE, exact match, within ±0.5) at the end",
    )
    args = ap.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    default_csv = os.path.join(
        repo_root,
        "data",
        "datasets",
        "ielts_task2",
        "processed_hf_multitask",
        "multitask_overall_criteria_from_source.csv",
    )
    csv_path = args.csv or default_csv
    if not os.path.isfile(csv_path):
        print(f"CSV not found: {csv_path}", file=sys.stderr)
        return 1

    rows = load_rows(csv_path, args.row, args.num)
    if not rows:
        print(f"No rows loaded (row={args.row}, num={args.num})", file=sys.stderr)
        return 1

    print(f"Base URL: {args.base_url}")
    print(f"CSV: {csv_path} (row {args.row}, num {args.num})")
    if args.summary:
        print("Mode: summary only")
    print()

    deltas_list: List[Dict[str, Optional[float]]] = []

    for i, gt in enumerate(rows):
        idx = args.row + i
        essay_text = (gt.get("text") or "").strip()
        topic_text = (gt.get("topic") or "").strip()
        if not essay_text or not topic_text:
            if not args.summary:
                print(f"[Row {idx}] Skipping: missing text or topic")
            continue
        if not args.summary:
            print(f"========== Row {idx} ==========")
            print(f"Topic (first 80 chars): {topic_text[:80]}...")
            print(f"Essay length: {len(essay_text)} chars, {len(essay_text.split())} words")
            print()
        pred = score_via_api(args.base_url, essay_text, topic_text)
        if pred is None:
            if not args.summary:
                print("  [FAIL] No response from API")
            continue
        if args.summary:
            d = get_deltas(gt, pred)
            deltas_list.append(d)
            delta_str = f"{d['overall']:+.1f}" if d.get("overall") is not None else "?"
            print(f"  Row {idx}: GT overall {gt.get('overall_score')} -> Pred {pred.get('overall_band')} (delta {delta_str})")
        else:
            print("  Ground truth (from CSV) vs Predicted (from API):")
            compare(gt, pred)

    if args.summary and deltas_list:
        # MAE per dimension
        keys = ["overall", "task_response", "coherence_cohesion", "lexical_resource", "grammatical_range"]
        n = len(deltas_list)
        print()
        print("=" * 60)
        print("SUMMARY (vs dataset ground truth)")
        print("=" * 60)
        for k in keys:
            vals = [abs(d[k]) for d in deltas_list if d.get(k) is not None]
            if vals:
                mae = sum(vals) / len(vals)
                exact = sum(1 for d in deltas_list if d.get(k) == 0)
                within_half = sum(1 for d in deltas_list if d.get(k) is not None and abs(d[k]) <= 0.5)
                print(f"  {k}: MAE={mae:.3f}  exact_match={exact}/{n}  within_±0.5={within_half}/{n}")
        # Overall only: exact, within ±0.5, max |error|
        overall_deltas = [d["overall"] for d in deltas_list if d.get("overall") is not None]
        if overall_deltas:
            exact_overall = sum(1 for d in overall_deltas if d == 0)
            within_half_overall = sum(1 for d in overall_deltas if abs(d) <= 0.5)
            max_err = max(abs(d) for d in overall_deltas)
            bias = sum(overall_deltas) / len(overall_deltas)
            print()
            print(f"  Overall band: exact={exact_overall}/{n}, within ±0.5={within_half_overall}/{n}, max |error|={max_err:.1f}, bias (pred-gt)={bias:+.2f}")
        print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
