"""
Essay scoring endpoint
"""
from __future__ import annotations

import math
import os

from fastapi import APIRouter, HTTPException
from app.models.schemas import ScoreRequest, ScoreResponse
from app.nlp.preprocessing import Preprocessor
from app.nlp.features import FeatureExtractor
from app.nlp.grammar_checker import GrammarChecker
from app.nlp.scoring import Scorer
from app.nlp.feedback import FeedbackGenerator
from app.ml.model_loader import ModelLoader

router = APIRouter()

# Initialize components (singleton pattern)
preprocessor = Preprocessor()
feature_extractor = FeatureExtractor()
grammar_checker = GrammarChecker()
scorer = Scorer()
feedback_generator = FeedbackGenerator()

# Optional: multi-task model (5 outputs: overall + TR/CC/LR/GRA) with hybrid/gating
_multitask_enabled = os.getenv("MULTITASK_MODEL_ENABLED", "true").lower() in {"1", "true", "yes"}
_multitask_subdir = os.getenv("MULTITASK_MODEL_SUBDIR", "multitask_overall_and_criteria")
_ml_multitask = ModelLoader()
_ml_multitask_loaded = _multitask_enabled and _ml_multitask.load_multitask_model(subdir=_multitask_subdir)

# Optional: legacy single-output overall band model (used only when multitask is disabled)
_ml_overall_enabled = os.getenv("ML_OVERALL_ENABLED", "true").lower() in {"1", "true", "yes"}
_ml_overall_subdir = os.getenv("OVERALL_BAND_MODEL_SUBDIR", "overall_band")
_ml_overall = ModelLoader()
_ml_overall_loaded = (
    not _ml_multitask_loaded
    and _ml_overall_enabled
    and _ml_overall.load_overall_band_model(subdir=_ml_overall_subdir)
)

def _round_to_half(x: float) -> float:
    return round(x * 2.0) / 2.0


def _scale_subscores_to_anchor(
    subs: dict[str, float], anchor_score: float
) -> dict[str, float]:
    """
    Scale rule-based sub_scores so their average equals the ML criterion (anchor).
    Strategy 1: ML-Anchored Scaling — keeps band and sub_scores consistent.
    Each scaled sub_score is also capped at anchor_score so no sub exceeds the criterion.
    """
    if not subs:
        return {}
    avg = sum(subs.values()) / len(subs)
    if avg <= 0:
        return subs
    ratio = anchor_score / avg
    anchor_half = _round_to_half(anchor_score)
    return {
        k: min(
            _round_to_half(max(0.0, min(9.0, v * ratio))),
            anchor_half,
        )
        for k, v in subs.items()
    }


def _apply_underlength_cap(overall: float, word_count: float) -> float:
    # Keep consistent with rule-based global cap behavior.
    if word_count < 180:
        return min(overall, 6.0)
    if word_count < 220:
        return min(overall, 6.5)
    if word_count < 250:
        return min(overall, 7.0)
    return overall


@router.post("/score", response_model=ScoreResponse)
async def score_essay(request: ScoreRequest):
    """
    Score an IELTS Writing essay
    
    Args:
        request: ScoreRequest containing essay_text, topic_text, topic_id
    
    Returns:
        ScoreResponse with band scores and feedback
    """
    try:
        # Step 1: Preprocessing
        processed_text = preprocessor.process(request.essay_text)
        
        # Step 2: Feature Extraction
        features = feature_extractor.extract_all_features(processed_text, request.topic_text)
        
        # Step 3: Grammar Error Detection
        grammar_errors = grammar_checker.check(request.essay_text)
        
        # Step 4: Scoring
        scoring_result = scorer.score(features, grammar_errors)

        # Step 4.1: Use fine-tuned multi-task model when loaded (no gating; ML is source of truth)
        word_count = float(features.get("task_response", {}).get("word_count", 0))
        ml_applied = False  # Only scale sub_scores when ML was actually used (avoid scaling by rule-based anchor)

        if _ml_multitask_loaded:
            try:
                _ml_max_len = int(os.getenv("MULTITASK_MAX_LENGTH", "384"))
                ml_result = _ml_multitask.predict_multitask(
                    topic_text=request.topic_text,
                    essay_text=request.essay_text,
                    max_length=_ml_max_len,
                )
                if ml_result is not None:
                    scoring_result["task_response"] = ml_result["task_response"]
                    scoring_result["coherence_cohesion"] = ml_result["coherence_cohesion"]
                    scoring_result["lexical_resource"] = ml_result["lexical_resource"]
                    scoring_result["grammatical_range_accuracy"] = ml_result["grammatical_range_accuracy"]
                    # Overall = average of four criteria (IELTS convention), then underlength cap
                    tr = ml_result["task_response"]
                    cc = ml_result["coherence_cohesion"]
                    lr = ml_result["lexical_resource"]
                    gra = ml_result["grammatical_range_accuracy"]
                    mean_criteria = (tr + cc + lr + gra) / 4.0
                    overall_from_criteria = _round_to_half(mean_criteria)
                    scoring_result["overall_band"] = float(
                        _apply_underlength_cap(overall_from_criteria, word_count)
                    )
                    ml_applied = True
            except Exception:
                pass  # Risk-controlled: never fail the endpoint due to ML inference.
        elif _ml_overall_loaded:
            try:
                pred = _ml_overall.predict_overall_band(
                    topic_text=request.topic_text,
                    essay_text=request.essay_text,
                )
                if pred is not None and math.isfinite(pred):
                    pred = max(0.0, min(float(pred), 9.0))
                    pred = _round_to_half(pred)
                    pred = _apply_underlength_cap(pred, word_count)
                    scoring_result["overall_band"] = float(pred)
            except Exception:
                pass

        # Compute scaled sub_scores BEFORE feedback so criterion_feedback gets them
        raw_subs = scoring_result.get("sub_scores", {})
        if _ml_multitask_loaded and ml_applied and raw_subs:
            scoring_result["sub_scores"] = {
                "task_response": _scale_subscores_to_anchor(
                    raw_subs.get("task_response", {}),
                    float(scoring_result["task_response"]),
                ),
                "coherence_cohesion": _scale_subscores_to_anchor(
                    raw_subs.get("coherence_cohesion", {}),
                    float(scoring_result["coherence_cohesion"]),
                ),
                "lexical_resource": _scale_subscores_to_anchor(
                    raw_subs.get("lexical_resource", {}),
                    float(scoring_result["lexical_resource"]),
                ),
                "grammatical_range_accuracy": _scale_subscores_to_anchor(
                    raw_subs.get("grammatical_range_accuracy", {}),
                    float(scoring_result["grammatical_range_accuracy"]),
                ),
            }
        elif _ml_multitask_loaded and not ml_applied:
            scoring_result["sub_scores"] = {}

        # Step 5: Feedback Generation (templates + optional RAG/Gemini)
        feedback = feedback_generator.generate(
            request.essay_text,
            scoring_result,
            features,
            grammar_errors,
            processed_text
        )
        
        # Format grammar errors for response
        grammar_errors_list = [
            {
                "message": err["message"],
                "replacements": err["replacements"],
                "category": err["category"]
            }
            for err in grammar_errors.get("grammar_errors", [])[:10]  # Limit to top 10
        ]

        # Extract new structured views from feedback payload if present
        # while keeping the original "feedback" dictionary backward-compatible.
        criterion_feedback = feedback.pop("criterion_feedback", [])
        paragraph_overview = feedback.pop("paragraph_overview", [])

        # sub_scores were already scaled and written into scoring_result before feedback
        sub_scores_out = scoring_result.get("sub_scores", {})

        return ScoreResponse(
            overall_band=scoring_result["overall_band"],
            scores={
                "task_response": scoring_result["task_response"],
                "coherence_cohesion": scoring_result["coherence_cohesion"],
                "lexical_resource": scoring_result["lexical_resource"],
                "grammatical_range_accuracy": scoring_result["grammatical_range_accuracy"]
            },
            sub_scores=sub_scores_out,
            feedback=feedback,
            grammar_errors=grammar_errors_list,
            criterion_feedback=criterion_feedback,
            paragraph_overview=paragraph_overview,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
