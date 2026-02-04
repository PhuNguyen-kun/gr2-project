"""
Pydantic schemas for request/response models
"""
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Literal


class ScoreRequest(BaseModel):
    """Request model for essay scoring"""
    essay_text: str = Field(..., description="The essay text to score")
    topic_text: str = Field(..., description="The topic/prompt text")
    topic_id: Optional[int] = Field(None, description="Topic ID (optional)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "essay_text": "In today's digital age...",
                "topic_text": "Some people think that...",
                "topic_id": 1
            }
        }


class SubScores(BaseModel):
    """Sub-scores for each criterion"""
    task_response: Dict[str, float] = Field(default_factory=dict)
    coherence_cohesion: Dict[str, float] = Field(default_factory=dict)
    lexical_resource: Dict[str, float] = Field(default_factory=dict)
    grammatical_range_accuracy: Dict[str, float] = Field(default_factory=dict)


CriterionKey = Literal[
    "task_response",
    "coherence_cohesion",
    "lexical_resource",
    "grammatical_range_accuracy",
]


class CriterionFeedback(BaseModel):
    """Structured feedback for a single criterion (TR/CC/LR/GRA)"""
    criterion: CriterionKey = Field(..., description="Criterion key")
    band: float = Field(..., ge=0, le=9, description="Band score for this criterion")
    summary: str = Field(..., description="Vietnamese summary for this criterion")
    bullets: List[str] = Field(
        default_factory=list,
        description="Bullet points for strengths/weaknesses",
    )
    sub_scores: Optional[Dict[str, float]] = Field(
        default=None,
        description="Optional detailed sub-scores, e.g. 'relevance_to_prompt'",
    )


class ParagraphOverview(BaseModel):
    """Overview + rewrite suggestion for a single paragraph"""
    index: int = Field(..., ge=0, description="0-based paragraph index")
    original_text: str = Field(..., description="Original paragraph text")
    comments_by_criterion: Dict[CriterionKey, List[str]] = Field(
        default_factory=dict,
        description="Comments grouped by criterion key",
    )
    rewrite_suggestion: Optional[str] = Field(
        default=None,
        description="Optional rewritten version of the paragraph",
    )


class ScoreResponse(BaseModel):
    """Response model for essay scoring"""
    overall_band: float = Field(..., ge=0, le=9, description="Overall band score")
    scores: Dict[str, float] = Field(
        ...,
        description="Scores for 4 criteria: task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy"
    )
    sub_scores: SubScores = Field(default_factory=SubScores)
    feedback: Dict[str, List] = Field(
        default_factory=dict,
        description="Detailed feedback including paragraphs, suggestions, vocabulary, grammar_structures"
    )
    grammar_errors: List[Dict] = Field(default_factory=list)
    # New, backward-compatible structured feedback fields
    criterion_feedback: List[CriterionFeedback] = Field(
        default_factory=list,
        description="Per-criterion feedback objects (TR/CC/LR/GRA)",
    )
    paragraph_overview: List[ParagraphOverview] = Field(
        default_factory=list,
        description="Per-paragraph overview including original vs rewrite and comments by criterion",
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "overall_band": 7.5,
                "scores": {
                    "task_response": 7.5,
                    "coherence_cohesion": 7.5,
                    "lexical_resource": 7.5,
                    "grammatical_range_accuracy": 7.5
                },
                "sub_scores": {},
                "feedback": {
                    "paragraphs": [],
                    "suggestions": [],
                    "vocabulary": [],
                    "grammar_structures": []
                },
                "grammar_errors": [],
                "criterion_feedback": [],
                "paragraph_overview": [],
            }
        }
    