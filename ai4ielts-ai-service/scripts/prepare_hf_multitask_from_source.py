import argparse
import os
import re
from typing import Dict, List

import pandas as pd


# Map various heading texts / labels to canonical keys.
LABEL_MAP: Dict[str, str] = {
    "Task Achievement": "tr",
    "Task Response": "tr",
    "Coherence and Cohesion": "cc",
    "Coherence & Cohesion": "cc",
    "Lexical Resource": "lr",
    "Grammatical Range and Accuracy": "gra",
    "Grammatical Range & Accuracy": "gra",
    "Overall Band Score": "overall_eval",
}


# Inline patterns such as:
# - **Task Achievement: [7]**
# - Task Achievement: 7.0
INLINE_SCORE_PATTERN = re.compile(
    r"(?:\*\*)?\s*"
    r"(?P<label>Task Achievement|Task Response|Coherence and Cohesion|Coherence & Cohesion|Lexical Resource|Grammatical Range and Accuracy|Grammatical Range & Accuracy|Overall Band Score)"
    r"\s*(?:\*\*)?\s*:\s*"
    r"(?:\[(?P<bracket>\d+(?:\.\d+)?)\]|(?P<plain>\d+(?:\.\d+)?))",
    flags=re.IGNORECASE,
)


# Suggested Band Score patterns, e.g.:
# - Suggested Band Score: 6.0
# - - Suggested Band Score (Task Achievement): 6.5
# - **Suggested Band Score (Grammatical Range and Accuracy): 6.0**
SUGGESTED_SCORE_PATTERN = re.compile(
    r"(?:\*\*|\*|-|\s)*"  # optional markdown/bullet prefixes
    r"Suggested\s+Band\s+Score"
    r"(?:\s*\((?P<label>[^)]+)\))?"  # optional '(Task Achievement)' qualifier
    r"\s*:\s*(?P<score>\d+(?:\.\d+)?)",
    flags=re.IGNORECASE,
)


def _normalise_label(raw: str) -> str:
    norm = re.sub(r"\s+", " ", raw).strip().lower()
    for k, v in LABEL_MAP.items():
        if re.sub(r"\s+", " ", k).strip().lower() == norm:
            return v
    return ""


def _parse_band_like(raw: str) -> float:
    """
    Parse band-like strings:
    - '7' / '7.0'
    - '<4' / '>7'
    - '6.5-7.0'  (take the average of the range)
    """
    s = str(raw).strip()
    m = re.match(
        r"^(?P<prefix>[<>])?\s*(?P<lo>\d+(?:\.\d+)?)(?:\s*-\s*(?P<hi>\d+(?:\.\d+)?))?$",
        s,
    )
    if not m:
        raise ValueError(f"cannot parse band-like value: {raw!r}")

    prefix = m.group("prefix") or ""
    lo = float(m.group("lo"))
    hi_str = m.group("hi")

    if hi_str:
        hi = float(hi_str)
        val = (lo + hi) / 2.0
    else:
        val = lo

    if prefix == "<":
        return val - 0.5
    if prefix == ">":
        return val + 0.5
    return val


def _find_score_in_chunk(chunk: str) -> float | None:
    """
    Given a chunk of text for a single criterion, find the first plausible band score.
    Priority:
    1) After 'Band Score' or 'Score'
    2) After a colon ':'
    3) First band-like token in the chunk
    """
    if not chunk:
        return None

    band_token = r"([<>]?\s*\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?)"

    # 1) 'Band Score' / 'Score'
    m = re.search(
        rf"(Band\s+Score|Score)\s*:?\s*(?P<val>{band_token})",
        chunk,
        flags=re.IGNORECASE,
    )
    if m:
        try:
            return _parse_band_like(m.group("val"))
        except ValueError:
            pass

    # 2) After a colon.
    m = re.search(rf":\s*(?P<val>{band_token})", chunk)
    if m:
        try:
            return _parse_band_like(m.group("val"))
        except ValueError:
            pass

    # 3) Fallback: first band-like token anywhere.
    m = re.search(band_token, chunk)
    if m:
        try:
            return _parse_band_like(m.group(1))
        except ValueError:
            pass

    return None


def parse_evaluation(evaluation: str) -> Dict[str, float]:
    """
    Parse the free-text 'evaluation' field into per-criteria bands, using:
    - Task Achievement: [7]
    - Task Achievement: 7.0
    - Suggested Band Score: 6.0 / Suggested Band Score (Task Achievement): 6.5
    """
    s = str(evaluation or "")
    out: Dict[str, float] = {}

    # Pass 1: inline "Label: score" patterns (with / without brackets).
    for m in INLINE_SCORE_PATTERN.finditer(s):
        raw_label = m.group("label").strip()
        score_str = m.group("bracket") or m.group("plain")
        if not score_str:
            continue
        key = _normalise_label(raw_label)
        if not key:
            continue
        out[key] = float(score_str)

    # Pass 2: "Suggested Band Score" lines.
    for m in SUGGESTED_SCORE_PATTERN.finditer(s):
        score = float(m.group("score"))
        raw_label = m.group("label")
        if raw_label:
            key = _normalise_label(raw_label.strip())
            if not key:
                continue
        else:
            # No per-criterion label -> treat as overall eval score.
            key = "overall_eval"

        # Only fill missing keys so inline scores stay authoritative.
        if key not in out:
            out[key] = score

    # Pass 3: chunking by criterion headings to rescue more patterns.
    # Headings often look like:
    # - "## Task Achievement:"
    # - "** Task Achievement:**"
    # - "Task Achievement:"
    heading_pattern = re.compile(
        r"(^|\n)[#>*\s]*"
        r"(?P<label>Task Achievement|Task Response|Coherence and Cohesion|Coherence & Cohesion|Lexical Resource|Grammatical Range and Accuracy|Grammatical Range & Accuracy)"
        r"\s*:?.*$",
        flags=re.IGNORECASE | re.MULTILINE,
    )

    headings: list[tuple[int, int, str]] = []
    for m in heading_pattern.finditer(s):
        raw_label = m.group("label")
        key = _normalise_label(raw_label)
        if not key:
            continue
        # store (start_of_chunk, heading_start, key)
        headings.append((m.end(), m.start(), key))

    # Sort by position in text (heading_start).
    headings.sort(key=lambda x: x[1])

    for i, (chunk_start, heading_start, key) in enumerate(headings):
        if key in out:
            continue  # already have a better signal
        end = headings[i + 1][1] if i + 1 < len(headings) else len(s)
        chunk = s[chunk_start:end]
        score = _find_score_in_chunk(chunk)
        if score is not None:
            out[key] = score

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default="data/datasets/ielts_task2/source_huggingface/train.csv",
        help="Raw HF train.csv with columns: prompt, essay, evaluation, band",
    )
    ap.add_argument(
        "--out-path",
        default=(
            "data/datasets/ielts_task2/processed_hf_multitask/"
            "multitask_overall_criteria_from_source.csv"
        ),
        help=(
            "Output CSV with columns: text, topic, overall_score, "
            "task_response, coherence_cohesion, lexical_resource, grammatical_range"
        ),
    )
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    df = df.rename(columns={"prompt": "topic_text", "essay": "essay_text"})

    # Use existing overall-band parser for consistency.
    from prepare_hf_overall import parse_band  # type: ignore

    df["band_overall"] = df["band"].apply(parse_band)

    # Collect per-criterion bands from 'evaluation'.
    tr_list: List[float] = []
    cc_list: List[float] = []
    lr_list: List[float] = []
    gra_list: List[float] = []
    overall_eval_list: List[float] = []

    for _, row in df.iterrows():
        parsed = parse_evaluation(row.get("evaluation", ""))
        tr_list.append(parsed.get("tr"))
        cc_list.append(parsed.get("cc"))
        lr_list.append(parsed.get("lr"))
        gra_list.append(parsed.get("gra"))
        overall_eval_list.append(parsed.get("overall_eval"))

    df["band_tr"] = tr_list
    df["band_cc"] = cc_list
    df["band_lr"] = lr_list
    df["band_gra"] = gra_list
    df["band_overall_eval"] = overall_eval_list

    total = len(df)
    mask = df[["band_tr", "band_cc", "band_lr", "band_gra"]].notna().all(axis=1)
    filtered = df.loc[
        mask,
        [
            "topic_text",
            "essay_text",
            "band_overall",
            "band_tr",
            "band_cc",
            "band_lr",
            "band_gra",
        ],
    ]

    # Map to final multi-task schema.
    df_out = pd.DataFrame(
        {
            "text": filtered["essay_text"],
            "topic": filtered["topic_text"],
            "overall_score": filtered["band_overall"],
            "task_response": filtered["band_tr"],
            "coherence_cohesion": filtered["band_cc"],
            "lexical_resource": filtered["band_lr"],
            "grammatical_range": filtered["band_gra"],
        }
    )

    os.makedirs(os.path.dirname(args.out_path), exist_ok=True)
    df_out.to_csv(args.out_path, index=False)

    print(f"Total rows in input: {total}")
    print(f"Rows with all 4 criteria (TR/CC/LR/GRA): {len(df_out)}")
    print(f"Saved cleaned multitask dataset to: {args.out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

