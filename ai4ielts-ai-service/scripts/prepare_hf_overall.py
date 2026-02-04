import argparse
import os
import re

import pandas as pd
from sklearn.model_selection import train_test_split


def parse_band(raw: str) -> float:
    """
    Parse the 'band' field from the HF CSV.

    Examples:
    - '7.5' -> 7.5
    - '7\\r\\r\\r...' -> 7.0
    - '<4' -> 3.5
    """
    s = str(raw).strip()
    s = s.replace("\r", "").replace("\n", "").strip()
    if not s:
        raise ValueError("empty band")

    if s.startswith("<"):
        m = re.match(r"^<\s*(\d+(?:\.\d+)?)$", s)
        if not m:
            raise ValueError(f"cannot parse band: {raw!r}")
        return float(m.group(1)) - 0.5

    m = re.match(r"^(\d+(?:\.\d+)?)$", s)
    if not m:
        raise ValueError(f"cannot parse band: {raw!r}")
    return float(m.group(1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default="data/datasets/ielts_task2/source_huggingface/train.csv",
        help="Path to HF train.csv",
    )
    ap.add_argument(
        "--out-dir",
        default="data/datasets/ielts_task2/processed_hf_overall",
        help="Output directory for processed train/val CSVs",
    )
    ap.add_argument("--val-size", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    df = df.rename(columns={"prompt": "topic_text", "essay": "essay_text"})
    df["band_overall"] = df["band"].apply(parse_band)

    # Keep only what we need for overall-band fine-tuning.
    out = df[["topic_text", "essay_text", "band_overall"]].dropna()

    train_df, val_df = train_test_split(
        out,
        test_size=args.val_size,
        random_state=args.seed,
        shuffle=True,
    )

    os.makedirs(args.out_dir, exist_ok=True)
    train_path = os.path.join(args.out_dir, "train.csv")
    val_path = os.path.join(args.out_dir, "val.csv")
    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)

    print("saved", train_path, "rows", len(train_df))
    print("saved", val_path, "rows", len(val_df))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

