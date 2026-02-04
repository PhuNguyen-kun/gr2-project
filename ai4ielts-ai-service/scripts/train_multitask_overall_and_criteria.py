import argparse
import os
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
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
    labels: List[float]  # [overall, TR, CC, LR, GRA]


class EssayMultiTaskDataset(torch.utils.data.Dataset):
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
        # Transformers regression with multiple targets expects a float tensor of shape (num_labels,)
        enc["labels"] = np.array(r.labels, dtype="float32")
        return enc


def build_text(topic: str, essay: str) -> str:
    return f"Prompt:\n{topic}\n\nEssay:\n{essay}"


def compute_metrics(eval_pred):
    preds, labels = eval_pred
    # preds shape: (batch, num_labels)
    # labels shape: (batch, num_labels)
    preds = preds.reshape(labels.shape)
    mae_per_dim = np.mean(np.abs(preds - labels), axis=0)
    mae_mean = float(np.mean(mae_per_dim))
    return {
        "mae_mean": mae_mean,
        "mae_overall": float(mae_per_dim[0]),
        "mae_tr": float(mae_per_dim[1]),
        "mae_cc": float(mae_per_dim[2]),
        "mae_lr": float(mae_per_dim[3]),
        "mae_gra": float(mae_per_dim[4]),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        default="data/datasets/ielts_task2/processed_hf_per_criteria/multitask_overall_criteria.csv",
        help=(
            "CSV with columns: text, topic, overall_score, "
            "task_response, coherence_cohesion, lexical_resource, grammatical_range"
        ),
    )
    ap.add_argument("--model-name", default="distilbert-base-uncased")
    ap.add_argument("--out-dir", default="data/models/multitask_overall_and_criteria")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--max-length", type=int, default=384)
    ap.add_argument("--val-size", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--max-train-rows",
        type=int,
        default=0,
        help="If >0, limit training rows (for quick experiments)",
    )
    ap.add_argument(
        "--max-val-rows",
        type=int,
        default=0,
        help="If >0, limit validation rows",
        )
    args = ap.parse_args()

    df = pd.read_csv(args.input)

    # Drop any rows with missing labels (defensive; the prep script already filters).
    df = df.dropna(
        subset=[
            "overall_score",
            "task_response",
            "coherence_cohesion",
            "lexical_resource",
            "grammatical_range",
        ]
    )

    train_df, val_df = train_test_split(
        df,
        test_size=args.val_size,
        random_state=args.seed,
        shuffle=True,
    )

    if args.max_train_rows and args.max_train_rows > 0:
        train_df = train_df.sample(
            n=min(args.max_train_rows, len(train_df)),
            random_state=args.seed,
        )
    if args.max_val_rows and args.max_val_rows > 0:
        val_df = val_df.sample(
            n=min(args.max_val_rows, len(val_df)),
            random_state=args.seed,
        )

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_name,
        num_labels=5,  # overall, TR, CC, LR, GRA
        problem_type="regression",
    )

    train_rows = [
        Row(
            text=build_text(r["topic"], r["text"]),
            labels=[
                float(r["overall_score"]),
                float(r["task_response"]),
                float(r["coherence_cohesion"]),
                float(r["lexical_resource"]),
                float(r["grammatical_range"]),
            ],
        )
        for _, r in train_df.iterrows()
    ]
    val_rows = [
        Row(
            text=build_text(r["topic"], r["text"]),
            labels=[
                float(r["overall_score"]),
                float(r["task_response"]),
                float(r["coherence_cohesion"]),
                float(r["lexical_resource"]),
                float(r["grammatical_range"]),
            ],
        )
        for _, r in val_df.iterrows()
    ]

    train_ds = EssayMultiTaskDataset(train_rows, tokenizer, max_length=args.max_length)
    val_ds = EssayMultiTaskDataset(val_rows, tokenizer, max_length=args.max_length)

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
        logging_steps=20,
        load_best_model_at_end=True,
        metric_for_best_model="mae_mean",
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

    # Quick MAE report on val set for reference.
    preds = trainer.predict(val_ds)
    y_true = preds.label_ids
    y_pred = preds.predictions
    y_pred = y_pred.reshape(y_true.shape)
    mae_per_dim = np.mean(np.abs(y_pred - y_true), axis=0)
    print(
        "val_MAE:",
        {
            "overall": float(mae_per_dim[0]),
            "TR": float(mae_per_dim[1]),
            "CC": float(mae_per_dim[2]),
            "LR": float(mae_per_dim[3]),
            "GRA": float(mae_per_dim[4]),
            "mean": float(np.mean(mae_per_dim)),
        },
    )

    print("saved multitask overall+criteria model to", args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

