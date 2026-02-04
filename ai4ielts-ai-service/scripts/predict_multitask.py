"""
Quick inference script for the multi-task model (5 outputs: overall, TR, CC, LR, GRA).
Usage: python scripts/predict_multitask.py
       or with args: --model-dir ... --topic "..." --essay "..."
"""
import argparse
import os
import sys

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def build_text(topic: str, essay: str) -> str:
    return f"Prompt:\n{topic}\n\nEssay:\n{essay}"


def round_band(x: float) -> float:
    """Round to nearest 0.5 (IELTS band)."""
    return round(x * 2) / 2.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--model-dir",
        default="data/models/multitask_overall_and_criteria",
        help="Path to saved multi-task model",
    )
    ap.add_argument("--topic", default="", help="Topic / prompt (or use default sample)")
    ap.add_argument("--essay", default="", help="Essay text (or use default sample)")
    ap.add_argument("--max-length", type=int, default=384)
    args = ap.parse_args()

    topic = args.topic or (
        "Some people think that children can learn more effectively by watching television "
        "than by reading books. To what extent do you agree or disagree?"
    )
    essay = args.essay or (
        "Nowadays, many people have many opinions about child learning. Some people say that "
        "television is better than books for children to learn things. In my opinion, I am disagree "
        "with this because I think books is still very important for study and TV is just for fun.\n\n"
        "First of all, watching TV have many good things because it has colors and sounds. Children "
        "likes to see pictures and they can remember easier. For example, if a child watch a program "
        "about animals on Discovery channel, they can see how the lion run and eat. It is very interest "
        "than just read a book with no pictures. Also, for small kids who cannot read yet, they can "
        "learn new words from the TV. But many children watch too much TV and it is not good for eyes "
        "and they become lazy.\n\n"
        "On the other hand, I beleave that reading books is more effective. Firstly, when child read "
        "book, they must think and use imagination. Television give all images so the brain not work "
        "hard. Books is the best way for education because it have more information. If children read "
        "many books, they will good at grammar and spelling. This is very need for them when they go "
        "to school and do exams. In many countries, teachers always want students to read more.\n\n"
        "In conclusion, although TV is a good tool for children see things vivid, but it cannot be "
        "better than books. Books help children develop their mind and learn better for a long time. "
        "So, parents should make children read more books than watch TV every day."
    )

    path = os.path.abspath(args.model_dir)
    if not os.path.isdir(path):
        print(f"Model dir not found: {path}", file=sys.stderr)
        return 1

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSequenceClassification.from_pretrained(path).to(device)
    model.eval()

    text = build_text(topic, essay)
    enc = tokenizer(
        text,
        truncation=True,
        padding="max_length",
        max_length=args.max_length,
        return_tensors="pt",
    )
    enc = {k: v.to(device) for k, v in enc.items()}

    with torch.no_grad():
        out = model(**enc)
        pred = out.logits.squeeze().float().cpu()

    if pred.dim() == 0:
        pred = pred.unsqueeze(0)
    pred = pred.numpy()
    # [overall, TR, CC, LR, GRA]
    names = ["overall", "task_response", "coherence_cohesion", "lexical_resource", "grammatical_range_accuracy"]
    raw = {k: float(pred[i]) for i, k in enumerate(names)}
    clipped = {k: max(0.0, min(9.0, v)) for k, v in raw.items()}
    rounded = {k: round_band(v) for k, v in clipped.items()}

    print("Multi-task model prediction (raw -> clipped -> band)")
    print("-" * 60)
    for k in names:
        print(f"  {k}: raw={raw[k]:.3f} -> band={rounded[k]}")
    print("-" * 60)
    print(f"  Overall band (rounded): {rounded['overall']}")
    print(f"  TR / CC / LR / GRA: {rounded['task_response']} / {rounded['coherence_cohesion']} / {rounded['lexical_resource']} / {rounded['grammatical_range_accuracy']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
