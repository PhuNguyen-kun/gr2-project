import argparse
import os
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import mean_absolute_error
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)


@dataclass
class Row:
    text: str
    label: float


class EssayDataset(torch.utils.data.Dataset):
    def __init__(self, rows: List[Row], tokenizer, max_length: int = 512):
        self.rows = rows
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int) -> Dict:
        r = self.rows[idx]
        enc = self.tokenizer(
            r.text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
        )
        enc["labels"] = float(r.label)
        return enc


def build_text(topic: str, essay: str) -> str:
    return f"Prompt:\n{topic}\n\nEssay:\n{essay}"


def compute_metrics(eval_pred):
    preds, labels = eval_pred
    preds = preds.reshape(-1)
    mae = mean_absolute_error(labels, preds)
    return {"mae": mae}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-csv", default="data/datasets/ielts_task2/processed_hf_overall/train.csv")
    ap.add_argument("--val-csv", default="data/datasets/ielts_task2/processed_hf_overall/val.csv")
    ap.add_argument("--model-name", default="distilbert-base-uncased")
    ap.add_argument("--out-dir", default="data/models/overall_band")
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--max-length", type=int, default=384)
    ap.add_argument("--max-train-rows", type=int, default=0, help="If >0, limit training rows (smoke test)")
    ap.add_argument("--max-val-rows", type=int, default=0, help="If >0, limit validation rows")
    args = ap.parse_args()

    train_df = pd.read_csv(args.train_csv)
    val_df = pd.read_csv(args.val_csv)
    if args.max_train_rows and args.max_train_rows > 0:
        train_df = train_df.sample(n=min(args.max_train_rows, len(train_df)), random_state=42)
    if args.max_val_rows and args.max_val_rows > 0:
        val_df = val_df.sample(n=min(args.max_val_rows, len(val_df)), random_state=42)

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_name,
        num_labels=1,
        problem_type="regression",
    )

    train_rows = [
        Row(
            text=build_text(r["topic_text"], r["essay_text"]),
            label=float(r["band_overall"]),
        )
        for _, r in train_df.iterrows()
    ]
    val_rows = [
        Row(
            text=build_text(r["topic_text"], r["essay_text"]),
            label=float(r["band_overall"]),
        )
        for _, r in val_df.iterrows()
    ]

    train_ds = EssayDataset(train_rows, tokenizer, max_length=args.max_length)
    val_ds = EssayDataset(val_rows, tokenizer, max_length=args.max_length)

    os.makedirs(args.out_dir, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=args.out_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.lr,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="steps",
        logging_steps=50,
        load_best_model_at_end=True,
        metric_for_best_model="mae",
        greater_is_better=False,
        fp16=torch.cuda.is_available(),
        report_to=[],
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        compute_metrics=compute_metrics,
        tokenizer=tokenizer,
    )

    trainer.train()
    trainer.save_model(args.out_dir)
    tokenizer.save_pretrained(args.out_dir)

    print("saved model to", args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

