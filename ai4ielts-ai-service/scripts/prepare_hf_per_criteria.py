import argparse
import os
import re
from typing import Dict, Tuple

import pandas as pd


LABEL_MAP: Dict[str, str] = {
    # Map various heading texts in the evaluation field to canonical criteria keys.
    "Task Achievement": "band_tr",
    "Task Response": "band_tr",
    "Coherence and Cohesion": "band_cc",
    "Coherence & Cohesion": "band_cc",
    "Lexical Resource": "band_lr",
    "Grammatical Range and Accuracy": "band_gra",
    "Grammatical Range & Accuracy": "band_gra",
    "Overall Band Score": "band_overall_eval",
}


INLINE_SCORE_PATTERN = re.compile(
    # Matches:
    # - **Task Achievement: [7]**
    # - **Task Achievement:** 5.0
    # - Task Achievement: 5
    r"(?:\*\*)?\s*(?P<label>[^*:\n]+?)\s*(?:\*\*)?\s*:\s*(?:\[(?P<bracket>\d+(?:\.\d+)?)\]|(?P<plain>\d+(?:\.\d+)?))",
    flags=re.IGNORECASE,
)

SUGGESTED_SCORE_PATTERN = re.compile(
    # Matches:
    # - Suggested Band Score: 6.0
    # - **Suggested Band Score: 6.0**
    # - - Suggested Band Score: 6.0
    # - Suggested Band Score (Task Achievement): 6.5
    # - **Suggested Band Score (Grammatical Range and Accuracy): 6.0**
    r"(?:\*\*|\*|-|\s)*"  # optional markdown/bullet prefixes
    r"(?:Suggested\s+)?"  # sometimes just 'Band Score'
    r"Band\s+Score"
    r"(?:\s*\([^)]+\))?"  # optional '(Task Achievement)' qualifier
    r"\s*:\s*(?P<score>\d+(?:\.\d+)?)",
    flags=re.IGNORECASE,
)

HEADING_PATTERN = re.compile(
    # Matches headings like:
    # - ## Task Achievement:
    # - **Task Achievement:**
    r"(?P<prefix>##|\*\*)\s*(?P<label>Task Achievement|Task Response|Coherence and Cohesion|Coherence & Cohesion|Lexical Resource|Grammatical Range and Accuracy|Grammatical Range & Accuracy|Overall Band Score)\s*:?(\*\*)?\s*$",
    flags=re.IGNORECASE | re.MULTILINE,
)


def parse_evaluation(evaluation: str) -> Dict[str, float]:
    """
    Parse the free-text 'evaluation' field from the HF CSV into per-criteria bands.

    Expected patterns (examples):
    - "**Task Achievement: [7]**"
    - "**Coherence and Cohesion: [7.5]**"
    - "**Lexical Resource: [7]**"
    - "**Grammatical Range and Accuracy: [7]**"
    - "**Overall Band Score: [7.5]**"
    """
    s = str(evaluation or "").strip()
    out: Dict[str, float] = {}

    # Pass 1: inline "Label: score" lines (with or without brackets/bold).
    for m in INLINE_SCORE_PATTERN.finditer(s):
        raw_label = m.group("label").strip()
        score_str = m.group("bracket") or m.group("plain")
        if not score_str:
            continue
        score = float(score_str)

        # Normalise label (case-insensitive, strip extra spaces).
        key = LABEL_MAP.get(raw_label, None)
        if key is None:
            # Try a more permissive match: collapse spaces and case.
            norm = re.sub(r"\s+", " ", raw_label).strip().lower()
            for k, v in LABEL_MAP.items():
                if re.sub(r"\s+", " ", k).strip().lower() == norm:
                    key = v
                    break
        if key is None:
            continue
        out[key] = score

    # Pass 2: section headings without inline score (lookahead for "Band Score: X").
    # Only fill missing keys to avoid overwriting better signals.
    for m in HEADING_PATTERN.finditer(s):
        raw_label = m.group("label").strip()
        key = None
        norm = re.sub(r"\s+", " ", raw_label).strip().lower()
        for k, v in LABEL_MAP.items():
            if re.sub(r"\s+", " ", k).strip().lower() == norm:
                key = v
                break
        if key is None or key in out:
            continue

        start = m.end()
        window = s[start : start + 600]
        sm = SUGGESTED_SCORE_PATTERN.search(window)
        if sm:
            out[key] = float(sm.group("score"))

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default="data/datasets/ielts_task2/source_huggingface/train.csv",
        help="Path to HF train.csv",
    )
    ap.add_argument(
        "--out-dir",
        default="data/datasets/ielts_task2/processed_hf_per_criteria",
        help="Output directory for processed CSV with per-criteria bands",
    )
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    df = df.rename(columns={"prompt": "topic_text", "essay": "essay_text"})

    # Base overall band (already parsed elsewhere, but keep here for completeness).
    # Import from sibling script without requiring a Python package structure.
    from prepare_hf_overall import parse_band  # type: ignore

    df["band_overall"] = df["band"].apply(parse_band)

    # Parse per-criteria bands from 'evaluation' free text.
    bands_tr = []
    bands_cc = []
    bands_lr = []
    bands_gra = []
    bands_overall_eval = []

    for _, row in df.iterrows():
        parsed = parse_evaluation(row.get("evaluation", ""))
        bands_tr.append(parsed.get("band_tr", None))
        bands_cc.append(parsed.get("band_cc", None))
        bands_lr.append(parsed.get("band_lr", None))
        bands_gra.append(parsed.get("band_gra", None))
        bands_overall_eval.append(parsed.get("band_overall_eval", None))

    df["band_tr"] = bands_tr
    df["band_cc"] = bands_cc
    df["band_lr"] = bands_lr
    df["band_gra"] = bands_gra
    df["band_overall_eval"] = bands_overall_eval

    # Keep only rows where at least the 4 criteria are present.
    mask = df[["band_tr", "band_cc", "band_lr", "band_gra"]].notna().all(axis=1)
    filtered = df.loc[mask, [
        "topic_text",
        "essay_text",
        "band_overall",
        "band_tr",
        "band_cc",
        "band_lr",
        "band_gra",
        "band_overall_eval",
    ]]

    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, "per_criteria.csv")
    filtered.to_csv(out_path, index=False)

    print("saved", out_path, "rows", len(filtered))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

