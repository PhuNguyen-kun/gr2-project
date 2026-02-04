"""
Scoring module - Rule-based scoring for IELTS Writing.
"""

from __future__ import annotations

from typing import Dict, Tuple, Any


class Scorer:
    """Score essays based on features using rule-based heuristics"""
    
    def __init__(self):
        """Initialize scorer"""
        pass
    
    def score(self, features: Dict, grammar_errors: Dict | None = None) -> Dict[str, Any]:
        """
        Score essay based on extracted features
        
        Args:
            features: Extracted features from FeatureExtractor
            grammar_errors: Grammar error information from GrammarChecker
        
        Returns:
            Dictionary with band scores and sub-scores
        """
        grammar_errors = grammar_errors or {}
        
        tr_sub = self._subscores_tr(features["task_response"])
        cc_sub = self._subscores_cc(features["coherence_cohesion"])
        lr_sub = self._subscores_lr(features["lexical_resource"], grammar_errors)
        gra_sub = self._subscores_gra(features["grammatical_range_accuracy"], grammar_errors)

        tr_score = self._aggregate_subscores(tr_sub)
        cc_score = self._aggregate_subscores(cc_sub)
        lr_score = self._aggregate_subscores(lr_sub)
        gra_score = self._aggregate_subscores(gra_sub)
        
        # Overall band is average of 4 criteria
        overall = (tr_score + cc_score + lr_score + gra_score) / 4

        # Global cap for under-length essays (IELTS Task 2 requires >= 250 words).
        wc = float(features.get("task_response", {}).get("word_count", 0))
        if wc < 180:
            overall = min(overall, 6.0)
        elif wc < 220:
            overall = min(overall, 6.5)
        elif wc < 250:
            overall = min(overall, 7.0)
        
        return {
            "overall_band": round(overall, 1),
            "task_response": round(tr_score, 1),
            "coherence_cohesion": round(cc_score, 1),
            "lexical_resource": round(lr_score, 1),
            "grammatical_range_accuracy": round(gra_score, 1),
            "sub_scores": {
                "task_response": tr_sub,
                "coherence_cohesion": cc_sub,
                "lexical_resource": lr_sub,
                "grammatical_range_accuracy": gra_sub,
            },
        }

    def _aggregate_subscores(self, sub_scores: Dict[str, float]) -> float:
        """Aggregate sub-scores to one criterion score."""
        if not sub_scores:
            return 5.0
        return self._round_half(sum(sub_scores.values()) / len(sub_scores))

    def _subscores_tr(self, tr: Dict) -> Dict[str, float]:
        """Compute TR sub-scores aligned with the example output."""
        word_count = float(tr.get("word_count", 0))
        topic_relevance = float(tr.get("topic_relevance", 0))
        topic_coverage = bool(tr.get("topic_coverage", 0))
        has_position = bool(tr.get("has_position", 0))
        has_conclusion = bool(tr.get("has_conclusion", 0))
        paragraph_count = int(tr.get("paragraph_count", 0))
        example_count = int(tr.get("example_count", 0))

        # Relevance to Prompt
        # This signal is inherently noisy with keyword overlap, so keep it less harsh and
        # also consider whether the essay covers the key entities in the prompt.
        if topic_relevance >= 0.85:
            relevance = 8.5
        elif topic_relevance >= 0.7:
            relevance = 8.0
        elif topic_relevance >= 0.55:
            relevance = 7.5
        elif topic_relevance >= 0.4:
            relevance = 7.0
        else:
            relevance = 6.5

        # Boost relevance if the essay clearly covers both sides of the prompt comparison.
        if topic_coverage and has_position:
            relevance = max(relevance, 7.5)

        # Clarity of Position
        if has_position and paragraph_count >= 3:
            clarity = 8.0
        elif has_position:
            clarity = 7.5
        else:
            clarity = 6.0

        # Depth of Ideas (proxy: examples + paragraph structure)
        if example_count >= 2 and paragraph_count >= 3:
            depth = 7.5
        elif example_count >= 1 and paragraph_count >= 4:
            depth = 7.5
        elif example_count >= 1 and paragraph_count >= 3:
            depth = 7.0
        elif paragraph_count >= 2:
            depth = 6.5
        else:
            depth = 6.0

        # Appropriateness of Format (intro/body/conclusion)
        if paragraph_count >= 4 and has_conclusion and has_position:
            format_score = 8.0
        elif paragraph_count >= 3 and has_conclusion and has_position:
            format_score = 7.5
        elif paragraph_count >= 3:
            format_score = 7.0
        else:
            format_score = 6.0

        # Relevant & Specific Examples
        if example_count >= 3:
            examples = 8.0
        elif example_count == 2:
            examples = 7.5
        elif example_count == 1:
            examples = 7.0
        else:
            examples = 6.0

        # Appropriate Word Count (IELTS task 2: >= 250)
        if word_count >= 320:
            wc = 8.5
        elif word_count >= 250:
            wc = 8.0
        elif word_count >= 220:
            wc = 6.5
        elif word_count >= 180:
            wc = 6.0
        else:
            wc = 5.5

        sub = {
            "relevance_to_prompt": self._clamp(relevance),
            "clarity_of_position": self._clamp(clarity),
            "depth_of_ideas": self._clamp(depth),
            "appropriateness_of_format": self._clamp(format_score),
            "relevant_specific_examples": self._clamp(examples),
            "appropriate_word_count": self._clamp(wc),
        }

        # Hard cap for under-length essays (prevents inflated TR on short texts)
        if word_count < 180:
            cap = 6.0
        elif word_count < 220:
            cap = 6.5
        elif word_count < 250:
            cap = 7.0
        else:
            cap = 9.0

        return {k: min(v, cap) for k, v in sub.items()}

    def _subscores_cc(self, cc: Dict) -> Dict[str, float]:
        """Compute CC sub-scores aligned with the example output."""
        linking_density = float(cc.get("linking_word_density", 0))
        paragraph_count = int(cc.get("paragraph_count", 0))
        avg_sentences_per_paragraph = float(cc.get("avg_sentences_per_paragraph", 0))
        type_token_ratio = float(cc.get("type_token_ratio", 0))
        has_intro = bool(cc.get("has_intro", 0))
        has_conclusion = bool(cc.get("has_conclusion", 0))

        # Logical Organization
        if paragraph_count >= 4 and 2 <= avg_sentences_per_paragraph <= 6:
            org = 8.0
        elif paragraph_count >= 3:
            org = 7.5
        else:
            org = 6.5

        # Effective Introduction & Conclusion
        if has_intro and has_conclusion:
            intro_conc = 7.5 if paragraph_count >= 3 else 7.0
        else:
            intro_conc = 6.5

        # Supported Main Points (proxy: paragraph count)
        if paragraph_count >= 4:
            supported = 7.5
        elif paragraph_count == 3:
            supported = 7.0
        else:
            supported = 6.5

        # Cohesive Devices Usage
        if linking_density >= 0.6:
            cohesive = 8.0
        elif linking_density >= 0.4:
            cohesive = 7.5
        elif linking_density >= 0.25:
            cohesive = 7.0
        else:
            cohesive = 6.5

        # Paragraphing
        if paragraph_count >= 4:
            para = 8.0
        elif paragraph_count >= 3:
            para = 7.5
        else:
            para = 6.5

        # Penalize cohesion if repetition is high (low TTR)
        if type_token_ratio < 0.55:
            cohesive -= 0.5

        return {
            "logical_organization": self._clamp(org),
            "effective_introduction_conclusion": self._clamp(intro_conc),
            "supported_main_points": self._clamp(supported),
            "cohesive_devices_usage": self._clamp(cohesive),
            "paragraphing": self._clamp(para),
        }

    def _subscores_lr(self, lr: Dict, grammar_errors: Dict) -> Dict[str, float]:
        """Compute LR sub-scores aligned with the example output."""
        ttr = float(lr.get("type_token_ratio", 0))
        advanced_ratio = float(lr.get("advanced_vocab_ratio", 0))
        avg_word_len = float(lr.get("avg_word_length", 0))
        long_word_ratio = float(lr.get("long_word_ratio", 0))
        spelling_errors = int(grammar_errors.get("spelling_error_count", 0))

        # Vocabulary Range
        if ttr >= 0.72 and advanced_ratio >= 0.03:
            vocab_range = 8.0
        elif ttr >= 0.67 and advanced_ratio >= 0.02:
            vocab_range = 7.5
        elif ttr >= 0.62:
            vocab_range = 7.0
        else:
            vocab_range = 6.5

        # Boost range when lexical sophistication is strong even if advanced_ratio is conservative.
        if ttr >= 0.6 and avg_word_len >= 5.2 and long_word_ratio >= 0.28:
            vocab_range = max(vocab_range, 7.5)
        if ttr >= 0.62 and avg_word_len >= 5.3 and long_word_ratio >= 0.30:
            vocab_range = max(vocab_range, 8.0)

        # Penalize clearly simple vocabulary (helps separate 5.5-6.5 from 7.5+)
        if avg_word_len < 4.9 and long_word_ratio < 0.22:
            vocab_range = min(vocab_range, 7.0)
        if avg_word_len < 4.7 and long_word_ratio < 0.18:
            vocab_range = min(vocab_range, 6.5)

        # Lexical Accuracy (proxy: spelling errors)
        if spelling_errors == 0:
            lexical_acc = 8.0
        elif spelling_errors <= 2:
            lexical_acc = 7.5
        elif spelling_errors <= 4:
            lexical_acc = 7.0
        else:
            lexical_acc = 6.5

        # Spelling and Word Formation
        if spelling_errors == 0 and avg_word_len >= 5.3:
            spell = 8.5
        elif spelling_errors == 0:
            spell = 8.0
        elif spelling_errors <= 2:
            spell = 7.5
        else:
            spell = 7.0

        return {
            "vocabulary_range": self._clamp(vocab_range),
            "lexical_accuracy": self._clamp(lexical_acc),
            "spelling_word_formation": self._clamp(spell),
        }

    def _subscores_gra(self, gra: Dict, grammar_errors: Dict) -> Dict[str, float]:
        """Compute GRA sub-scores aligned with the example output."""
        complexity_ratio = float(gra.get("complexity_ratio", 0))
        passive_count = int(gra.get("passive_voice_count", 0))
        conditional_count = int(gra.get("conditional_count", 0))
        relative_clause_count = int(gra.get("relative_clause_count", 0))
        sentence_length_variance = float(gra.get("sentence_length_variance", 0))

        error_rate = float(grammar_errors.get("error_rate", 0))
        grammar_error_count = int(grammar_errors.get("grammar_error_count", 0))

        # Sentence Structure Variety
        variety = 6.5
        if complexity_ratio >= 0.45:
            variety += 1.0
        elif complexity_ratio >= 0.3:
            variety += 0.5
        if passive_count > 0:
            variety += 0.2
        if conditional_count > 0:
            variety += 0.2
        if relative_clause_count > 0:
            variety += 0.2
        if sentence_length_variance >= 18:
            variety += 0.2

        # Grammar Accuracy
        if error_rate <= 0.01 and grammar_error_count <= 2:
            acc = 8.0
        elif error_rate <= 0.02:
            acc = 7.5
        elif error_rate <= 0.05:
            acc = 7.5
        elif error_rate <= 0.1:
            acc = 7.0
        else:
            acc = 6.5

        # Punctuation Usage (proxy: reuse accuracy + sentence structure variety)
        punct = (acc + variety) / 2

        return {
            "sentence_structure_variety": self._clamp(variety),
            "grammar_accuracy": self._clamp(acc),
            "punctuation_usage": self._clamp(punct),
        }

    def _clamp(self, score: float) -> float:
        """Clamp to IELTS band range and round to nearest 0.5."""
        return self._round_half(max(0.0, min(score, 9.0)))

    def _round_half(self, x: float) -> float:
        """Round to nearest 0.5."""
        return round(x * 2) / 2
