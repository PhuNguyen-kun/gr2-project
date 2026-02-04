import argparse
import os
from typing import List

import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default="data/datasets/ielts_task2/processed_hf_per_criteria/per_criteria.csv",
        help=(
            "CSV produced by prepare_hf_per_criteria.py "
            "with columns: topic_text, essay_text, band_overall, "
            "band_tr, band_cc, band_lr, band_gra"
        ),
    )
    ap.add_argument(
        "--out-path",
        default="data/datasets/ielts_task2/processed_hf_per_criteria/multitask_overall_criteria.csv",
        help=(
            "Output CSV for phase fine-tune, with columns: "
            "text, topic, overall_score, task_response, "
            "coherence_cohesion, lexical_resource, grammatical_range"
        ),
    )
    args = ap.parse_args()

    df = pd.read_csv(args.input)

    # Drop any rows without all four criteria scores.
    crit_cols: List[str] = ["band_tr", "band_cc", "band_lr", "band_gra"]
    before = len(df)
    df = df.dropna(subset=crit_cols)
    after = len(df)

    # Map original HF column names to the training-ready schema.
    df_out = pd.DataFrame(
        {
            "text": df["essay_text"],
            "topic": df["topic_text"],
            "overall_score": df["band_overall"],
            "task_response": df["band_tr"],
            "coherence_cohesion": df["band_cc"],
            "lexical_resource": df["band_lr"],
            "grammatical_range": df["band_gra"],
        }
    )

    os.makedirs(os.path.dirname(args.out_path), exist_ok=True)
    df_out.to_csv(args.out_path, index=False)

    print(f"Total rows in input: {before}")
    print(f"Rows with all 4 criteria (TR/CC/LR/GRA): {after}")
    print(f"Saved cleaned multitask dataset to: {args.out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

