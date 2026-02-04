"""Model loader for fine-tuned models."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# Multi-task output order: overall, task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy
MULTITASK_KEYS = [
    "overall",
    "task_response",
    "coherence_cohesion",
    "lexical_resource",
    "grammatical_range_accuracy",
]


def _round_band(x: float) -> float:
    """Round to nearest 0.5 (IELTS band)."""
    return round(x * 2.0) / 2.0


class ModelLoader:
    """Load and run fine-tuned ML models."""

    def __init__(self, model_path: Optional[str] = None):
        self.model_root = model_path or os.getenv("MODEL_PATH", "./data/models")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.model = None
        self.tokenizer = None

    def load_overall_band_model(self, subdir: str = "overall_band") -> bool:
        """Load the overall band regression model if present."""
        path = os.path.join(self.model_root, subdir)
        if not os.path.isdir(path):
            return False

        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModelForSequenceClassification.from_pretrained(path).to(self.device)
        self.model.eval()
        return True

    def load_multitask_model(self, subdir: str = "multitask_overall_and_criteria") -> bool:
        """Load the multi-task model (5 outputs: overall + TR, CC, LR, GRA) if present."""
        path = os.path.join(self.model_root, subdir)
        if not os.path.isdir(path):
            return False

        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModelForSequenceClassification.from_pretrained(path).to(self.device)
        self.model.eval()
        return True

    def predict_overall_band(self, topic_text: str, essay_text: str, max_length: int = 384) -> Optional[float]:
        """Predict overall band as a float using the loaded regression model."""
        if self.model is None or self.tokenizer is None:
            return None

        text = f"Prompt:\n{topic_text}\n\nEssay:\n{essay_text}"
        enc = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=max_length,
            return_tensors="pt",
        )
        enc = {k: v.to(self.device) for k, v in enc.items()}
        with torch.no_grad():
            out = self.model(**enc)
            pred = out.logits.squeeze().float().cpu().item()
        return float(pred)

    def predict_multitask(
        self,
        topic_text: str,
        essay_text: str,
        max_length: int = 384,
    ) -> Optional[Dict[str, float]]:
        """
        Predict overall + 4 criteria using the loaded multi-task model.
        Returns dict with keys: overall, task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy.
        Values are clipped to [0, 9] and rounded to nearest 0.5.
        """
        if self.model is None or self.tokenizer is None:
            return None

        text = f"Prompt:\n{topic_text}\n\nEssay:\n{essay_text}"
        enc = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=max_length,
            return_tensors="pt",
        )
        enc = {k: v.to(self.device) for k, v in enc.items()}
        with torch.no_grad():
            out = self.model(**enc)
            pred = out.logits.squeeze().float().cpu()

        if pred.dim() == 0:
            pred = pred.unsqueeze(0)
        pred = pred.numpy()
        if pred.size < 5:
            return None

        result: Dict[str, float] = {}
        for i, key in enumerate(MULTITASK_KEYS):
            raw = float(pred[i])
            clipped = max(0.0, min(9.0, raw))
            result[key] = _round_band(clipped)
        return result
