"""
Feedback generation module.

- Uses templates as a deterministic fallback.
- Optionally uses Gemini RAG to generate richer paragraph-level feedback.
"""

from __future__ import annotations

import os
import re
import hashlib
from typing import Dict, List, Any

from app.rag import GeminiFeedbackRag

# Human-readable Vietnamese labels for sub_score keys (no raw snake_case in UI/bullets)
SUB_SCORE_LABELS_VI: Dict[str, str] = {
    "relevance_to_prompt": "Liên quan đến đề bài",
    "clarity_of_position": "Rõ ràng quan điểm",
    "depth_of_ideas": "Độ sâu ý tưởng",
    "appropriateness_of_format": "Phù hợp bố cục",
    "relevant_specific_examples": "Ví dụ cụ thể",
    "appropriate_word_count": "Số từ phù hợp",
    "logical_organization": "Tổ chức logic",
    "effective_introduction_conclusion": "Mở bài & kết luận",
    "supported_main_points": "Luận điểm có hỗ trợ",
    "cohesive_devices_usage": "Từ nối & liên kết",
    "paragraphing": "Chia đoạn",
    "vocabulary_range": "Phạm vi từ vựng",
    "lexical_accuracy": "Chính xác từ vựng",
    "spelling_word_formation": "Chính tả & cấu tạo từ",
    "sentence_structure_variety": "Đa dạng cấu trúc câu",
    "grammar_accuracy": "Chính xác ngữ pháp",
    "punctuation_usage": "Dấu câu",
}


def _sanitize_bullet_sub_score_keys(text: str) -> str:
    """Replace raw sub_score keys in (key: value) with Vietnamese labels."""
    if not text or not isinstance(text, str):
        return text
    result = text
    for key, label in SUB_SCORE_LABELS_VI.items():
        result = re.sub(
            r"\(\s*" + re.escape(key) + r"\s*:\s*([\d.]+)\s*\)",
            f"({label}: \\1)",
            result,
        )
    return result


class FeedbackGenerator:
    """Generate feedback for essays using templates and optional RAG"""
    
    def __init__(self):
        """Initialize feedback generator"""
        self._rag_enabled = os.getenv("RAG_ENABLED", "true").lower() in {"1", "true", "yes"}
        self._rag: GeminiFeedbackRag | None = None
        self._rag_cache: Dict[str, Dict[str, Any]] = {}
        if self._rag_enabled and os.getenv("GEMINI_API_KEY", "").strip():
            try:
                self._rag = GeminiFeedbackRag()
            except Exception:
                self._rag = None
    
    def generate(self, essay_text: str, scores: Dict, features: Dict, grammar_errors: Dict, processed_text: Dict) -> Dict:
        """
        Generate feedback for essay
        
        Args:
            essay_text: Original essay text
            scores: Band scores
            features: Extracted features
            grammar_errors: Grammar error information
            processed_text: Processed text information
        
        Returns:
            Dictionary with feedback
        """
        suggestions = self._generate_suggestions(scores, features, grammar_errors)

        # Always generate template paragraph feedback first (never empty).
        paragraph_feedback = self._generate_paragraph_feedback(processed_text, scores, features)

        # Optionally enhance a subset of paragraphs with RAG + Gemini.
        if self._rag is not None:
            rag_overlay = self._generate_paragraph_feedback_rag(
                processed_text=processed_text,
                scores=scores,
                sub_scores=scores.get("sub_scores", {}),
                grammar_errors=grammar_errors,
            )
            paragraph_feedback = self._merge_paragraph_feedback(
                base=paragraph_feedback,
                overlay=rag_overlay,
            )

        vocabulary_feedback = self._generate_vocabulary_feedback(features)
        grammar_feedback = self._generate_grammar_feedback(grammar_errors, features)

        # Structured per-criterion: Gemini RAG (Vietnamese summary + bullets) or template fallback
        structured_criterion = None
        if self._rag is not None:
            try:
                sub_scores = scores.get("sub_scores") or {}
                structured_criterion = self._rag.generate_criterion_feedback(
                    scores=scores,
                    sub_scores=sub_scores,
                )
            except Exception:
                structured_criterion = None
        if not structured_criterion or len(structured_criterion) != 4:
            structured_criterion = self._generate_criterion_feedback_structured(
                scores=scores,
                features=features,
            )

        # Replace raw sub_score keys (e.g. clarity_of_position) with Vietnamese labels in bullets
        for item in structured_criterion or []:
            bullets = item.get("bullets") or []
            item["bullets"] = [_sanitize_bullet_sub_score_keys(b) for b in bullets]

        # Overwrite criterion_feedback.sub_scores with API sub_scores (scaled when ML applied)
        # so UI never shows Gemini/template sub_scores that can be higher than band
        api_subs = scores.get("sub_scores") or {}
        for item in structured_criterion or []:
            key = item.get("criterion")
            if key:
                item["sub_scores"] = dict(api_subs.get(key) or {})

        structured_paragraphs = self._generate_paragraph_overview_structured(
            processed_text=processed_text,
            scores=scores,
            paragraph_feedback=paragraph_feedback,
        )
        
        return {
            "paragraphs": paragraph_feedback,
            "suggestions": suggestions,
            "vocabulary": vocabulary_feedback,
            "grammar_structures": grammar_feedback,
            # New, optional structured views (backward compatible for existing clients)
            "criterion_feedback": structured_criterion,
            "paragraph_overview": structured_paragraphs,
        }

    def _merge_paragraph_feedback(
        self,
        base: List[Dict[str, Any]],
        overlay: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Merge RAG results into template feedback.

        - Keep base comments for all paragraphs
        - If overlay provides comments, replace base comments with overlay comments
        - If overlay provides rewrite_suggestion, set it
        """
        if not overlay:
            return base

        by_type_and_text = {(p.get("paragraph_type"), p.get("text")): p for p in overlay}
        out: List[Dict[str, Any]] = []
        for p in base:
            key = (p.get("paragraph_type"), p.get("text"))
            o = by_type_and_text.get(key)
            if not o:
                out.append(p)
                continue

            merged = dict(p)
            o_comments = o.get("comments") or []
            if o_comments:
                merged["comments"] = o_comments
            o_rewrite = o.get("rewrite_suggestion")
            if o_rewrite:
                merged["rewrite_suggestion"] = o_rewrite
            o_cbc = o.get("comments_by_criterion")
            if isinstance(o_cbc, dict):
                merged["comments_by_criterion"] = o_cbc
            out.append(merged)
        return out

    def _generate_paragraph_feedback_rag(
        self,
        processed_text: Dict[str, Any],
        scores: Dict[str, Any],
        sub_scores: Dict[str, Any],
        grammar_errors: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        paragraphs = processed_text.get("paragraphs", [])
        if not paragraphs:
            return []

        total = len(paragraphs)
        # RAG for all paragraphs so every paragraph gets comments_by_criterion (all 4) + rewrite_suggestion
        max_paras = int(os.getenv("RAG_MAX_PARAGRAPHS", "0"))  # 0 = no limit (all paragraphs)
        if max_paras <= 0:
            max_paras = total

        # Pick paragraphs: all by default; if RAG_MAX_PARAGRAPHS set, prioritize intro/conclusion/short
        candidates: List[tuple[int, int]] = []
        for i, para in enumerate(paragraphs):
            wc = len(para.split())
            para_type = self._identify_paragraph_type(i, total)
            priority = 0
            if para_type == "conclusion":
                priority += 50
            if para_type == "introduction":
                priority += 20
            if wc < 40:
                priority += 80
            elif wc < 70:
                priority += 40
            candidates.append((priority, i))

        candidates.sort(reverse=True)
        picked_idx = set([i for (_, i) in candidates[:max_paras]])

        out: List[Dict[str, Any]] = []
        for i, para in enumerate(paragraphs):
            para_type = self._identify_paragraph_type(i, total)

            comments: List[str] = []
            rewrite = None
            comments_by_criterion: Dict[str, List[str]] | None = None

            if i in picked_idx:
                cache_key = hashlib.sha256((para_type + "\n" + para).encode("utf-8")).hexdigest()
                cached = self._rag_cache.get(cache_key)
                if cached is None:
                    para_errors = (grammar_errors.get("grammar_errors") or [])[:10]
                    rag_res = self._rag.generate_paragraph_feedback(
                        paragraph_text=para,
                        paragraph_type=para_type,
                        scores=scores,
                        sub_scores=sub_scores,
                        grammar_errors=para_errors,
                    )
                    self._rag_cache[cache_key] = rag_res
                    cached = rag_res

                comments = cached.get("comments", []) or []
                rewrite = cached.get("rewrite_suggestion")
                cb = cached.get("comments_by_criterion")
                if isinstance(cb, dict):
                    comments_by_criterion = cb

            out.append(
                {
                    "paragraph_type": para_type,
                    "text": para,
                    "comments": comments,
                    "rewrite_suggestion": rewrite,
                    "comments_by_criterion": comments_by_criterion,
                }
            )

        return out
    
    def _generate_suggestions(self, scores: Dict, features: Dict, grammar_errors: Dict) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        # Task Response suggestions
        tr_score = scores.get("task_response", 0)
        tr_features = features.get("task_response", {})
        
        if tr_score < 7.0:
            if not tr_features.get("meets_minimum", 0):
                suggestions.append("Bài viết còn ngắn. Nên đạt ít nhất 250 từ để đáp ứng yêu cầu tối thiểu.")
            if tr_features.get("topic_relevance", 0) < 0.6:
                suggestions.append("Nên trả lời đủ các phần của câu hỏi và bám sát chủ đề hơn.")
            if not tr_features.get("has_position", 0):
                suggestions.append("Cần nêu rõ quan điểm của bạn trong phần mở bài.")
            if not tr_features.get("has_examples", 0):
                suggestions.append("Nên đưa ví dụ cụ thể để hỗ trợ luận điểm.")
        
        # Coherence & Cohesion suggestions
        cc_score = scores.get("coherence_cohesion", 0)
        cc_features = features.get("coherence_cohesion", {})
        
        if cc_score < 7.0:
            if cc_features.get("linking_word_density", 0) < 0.3:
                suggestions.append("Nên dùng thêm từ nối (however, moreover, therefore, furthermore) để liên kết ý.")
            if cc_features.get("paragraph_count", 0) < 3:
                suggestions.append("Nên chia bài rõ ràng: mở bài, các đoạn thân bài và kết bài.")
        
        # Lexical Resource suggestions
        lr_score = scores.get("lexical_resource", 0)
        lr_features = features.get("lexical_resource", {})
        
        if lr_score < 7.0:
            if lr_features.get("type_token_ratio", 0) < 0.6:
                suggestions.append("Nên đa dạng từ vựng hơn, tránh lặp lại cùng một từ.")
            if lr_features.get("advanced_vocab_ratio", 0) < 0.02:
                suggestions.append("Nên dùng thêm từ vựng học thuật để thể hiện vốn từ phong phú hơn.")
        
        # Grammatical Range & Accuracy suggestions
        gra_score = scores.get("grammatical_range_accuracy", 0)
        gra_features = features.get("grammatical_range_accuracy", {})
        grammar_error_count = grammar_errors.get("grammar_error_count", 0)
        
        if gra_score < 7.0:
            if grammar_error_count > 5:
                suggestions.append(f"Bài có {grammar_error_count} lỗi ngữ pháp. Nên kiểm tra kỹ, đặc biệt thì động từ và sự hòa hợp chủ ngữ – động từ.")
            if gra_features.get("complexity_ratio", 0) < 0.3:
                suggestions.append("Nên dùng thêm câu phức (compound và complex) để thể hiện độ đa dạng ngữ pháp.")
            if gra_features.get("passive_voice_count", 0) == 0:
                suggestions.append("Có thể dùng thể bị động và các cấu trúc ngữ pháp khác để đa dạng hóa.")
        
        return suggestions
    
    def _generate_paragraph_feedback(self, processed_text: Dict, scores: Dict, features: Dict) -> List[Dict]:
        """Generate feedback for each paragraph"""
        paragraphs = processed_text.get("paragraphs", [])
        paragraph_feedback = []
        
        for i, para in enumerate(paragraphs):
            para_type = self._identify_paragraph_type(i, len(paragraphs))
            
            feedback = {
                "paragraph_type": para_type,
                "text": para,
                "comments": [],
                "rewrite_suggestion": None
            }
            
            # Add comments based on paragraph type (Vietnamese)
            if para_type == "introduction":
                if features.get("task_response", {}).get("has_position", 0):
                    feedback["comments"].append("Mở bài tốt, đã nêu rõ quan điểm.")
                else:
                    feedback["comments"].append("Nên nêu rõ quan điểm của bạn trong phần mở bài.")
            
            elif para_type == "body":
                word_count = len(para.split())
                if word_count < 50:
                    feedback["comments"].append("Đoạn này có thể phát triển thêm với chi tiết và ví dụ.")
                else:
                    feedback["comments"].append("Đoạn đã có ý chính rõ. Có thể bổ sung ví dụ cụ thể để luận điểm mạnh hơn.")
            
            elif para_type == "conclusion":
                if features.get("coherence_cohesion", {}).get("has_conclusion", 0):
                    feedback["comments"].append("Kết bài tốt, tóm tắt được ý chính.")
                else:
                    feedback["comments"].append("Nên đảm bảo phần kết tóm tắt rõ các luận điểm chính.")
            
            paragraph_feedback.append(feedback)
        
        return paragraph_feedback
    
    def _generate_vocabulary_feedback(self, features: Dict) -> List[str]:
        """Generate vocabulary-related feedback (Vietnamese)"""
        feedback = []
        lr_features = features.get("lexical_resource", {})
        
        type_token_ratio = lr_features.get("type_token_ratio", 0)
        if type_token_ratio < 0.6:
            feedback.append("Từ vựng còn lặp lại. Nên dùng từ đồng nghĩa để đa dạng hóa.")
        
        advanced_vocab_ratio = lr_features.get("advanced_vocab_ratio", 0)
        if advanced_vocab_ratio < 0.02:
            feedback.append("Nên dùng thêm từ vựng học thuật để thể hiện vốn từ rộng hơn.")
        
        return feedback
    
    def _generate_grammar_feedback(self, grammar_errors: Dict, features: Dict) -> List[str]:
        """Generate grammar structure feedback (Vietnamese)"""
        feedback = []
        gra_features = features.get("grammatical_range_accuracy", {})
        
        complexity_ratio = gra_features.get("complexity_ratio", 0)
        if complexity_ratio < 0.3:
            feedback.append("Nên dùng thêm câu phức để thể hiện độ đa dạng ngữ pháp.")
        
        passive_count = gra_features.get("passive_voice_count", 0)
        if passive_count == 0:
            feedback.append("Có thể dùng thể bị động trong ngữ cảnh phù hợp để đa dạng cấu trúc.")
        
        conditional_count = gra_features.get("conditional_count", 0)
        if conditional_count == 0:
            feedback.append("Dùng câu điều kiện (if, unless) giúp thể hiện phạm vi ngữ pháp tốt hơn.")
        
        return feedback
    
    def _identify_paragraph_type(self, index: int, total: int) -> str:
        """Identify paragraph type based on position"""
        if index == 0:
            return "introduction"
        elif index == total - 1:
            return "conclusion"
        else:
            return "body"

    # ------------------------------------------------------------------
    # New structured helpers for UI-friendly feedback
    # ------------------------------------------------------------------

    def _generate_criterion_feedback_structured(
        self,
        scores: Dict[str, Any],
        features: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Generate per-criterion feedback objects:
        - Keeps logic deterministic (rule-based templates)
        - Text is in Vietnamese, optimized for UI display
        """
        out: List[Dict[str, Any]] = []

        tr_score = float(scores.get("task_response", 0.0))
        cc_score = float(scores.get("coherence_cohesion", 0.0))
        lr_score = float(scores.get("lexical_resource", 0.0))
        gra_score = float(scores.get("grammatical_range_accuracy", 0.0))

        sub_scores = scores.get("sub_scores") or {}

        # Task Response
        tr_feats = features.get("task_response", {})
        tr_bullets: List[str] = []
        if tr_feats.get("meets_minimum", 0):
            tr_bullets.append("Độ dài bài viết đạt/tiệm cận yêu cầu tối thiểu cho Task 2.")
        else:
            tr_bullets.append("Bài viết có nguy cơ thiếu số từ, cần đảm bảo tối thiểu ~250 từ.")
        if tr_feats.get("has_position", 0):
            tr_bullets.append("Có nêu rõ quan điểm về vấn đề trong đề bài.")
        else:
            tr_bullets.append("Cần nêu rõ lập trường/quan điểm trong phần mở bài.")
        if tr_feats.get("has_examples", 0):
            tr_bullets.append("Đã sử dụng ví dụ để minh hoạ luận điểm.")

        out.append(
            {
                "criterion": "task_response",
                "band": tr_score,
                "summary": "Mức độ trả lời đúng yêu cầu đề bài, phát triển ý và ví dụ minh hoạ.",
                "bullets": tr_bullets,
                "sub_scores": sub_scores.get("task_response") or {},
            }
        )

        # Coherence & Cohesion
        cc_feats = features.get("coherence_cohesion", {})
        cc_bullets: List[str] = []
        if cc_feats.get("paragraph_count", 0) >= 4:
            cc_bullets.append("Bài viết được chia đoạn rõ ràng (mở bài, thân bài, kết bài).")
        else:
            cc_bullets.append("Nên chia bài viết thành các đoạn rõ ràng hơn (mở bài, 2 thân bài, kết bài).")
        if cc_feats.get("linking_word_density", 0.0) >= 0.3:
            cc_bullets.append("Sử dụng tương đối đa dạng từ nối để liên kết ý.")
        else:
            cc_bullets.append("Có thể bổ sung thêm từ nối (however, moreover, therefore, in addition,...) để mạch văn trôi chảy hơn.")

        out.append(
            {
                "criterion": "coherence_cohesion",
                "band": cc_score,
                "summary": "Cách tổ chức đoạn, mạch luận điểm và sử dụng từ nối.",
                "bullets": cc_bullets,
                "sub_scores": sub_scores.get("coherence_cohesion") or {},
            }
        )

        # Lexical Resource
        lr_feats = features.get("lexical_resource", {})
        lr_bullets: List[str] = []
        ttr = lr_feats.get("type_token_ratio", 0.0)
        adv_ratio = lr_feats.get("advanced_vocab_ratio", 0.0)
        if ttr >= 0.6:
            lr_bullets.append("Từ vựng tương đối đa dạng, tránh lặp lại quá nhiều.")
        else:
            lr_bullets.append("Cần đa dạng hoá từ vựng, tránh lặp lại các từ khoá chính.")
        if adv_ratio >= 0.02:
            lr_bullets.append("Đã có sử dụng một số từ/cụm từ mang tính học thuật.")
        else:
            lr_bullets.append("Có thể bổ sung thêm collocations/cụm từ mang tính học thuật phù hợp chủ đề.")

        out.append(
            {
                "criterion": "lexical_resource",
                "band": lr_score,
                "summary": "Độ đa dạng và phù hợp của từ vựng theo chủ đề.",
                "bullets": lr_bullets,
                "sub_scores": sub_scores.get("lexical_resource") or {},
            }
        )

        # Grammatical Range & Accuracy
        gra_feats = features.get("grammatical_range_accuracy", {})
        gra_bullets: List[str] = []
        complexity_ratio = gra_feats.get("complexity_ratio", 0.0)
        if complexity_ratio >= 0.3:
            gra_bullets.append("Đã sử dụng cả câu đơn và câu phức để triển khai ý.")
        else:
            gra_bullets.append("Nên tăng tỉ lệ câu phức (because, although, which, that, if,...) để thể hiện độ linh hoạt cấu trúc.")
        if gra_feats.get("passive_voice_count", 0) > 0:
            gra_bullets.append("Có sử dụng cấu trúc bị động và một số mẫu câu đa dạng.")
        gra_bullets.append("Cần chú ý kiểm soát lỗi ngữ pháp nhỏ để tránh ảnh hưởng đến độ chính xác tổng thể.")

        out.append(
            {
                "criterion": "grammatical_range_accuracy",
                "band": gra_score,
                "summary": "Độ đa dạng và chính xác của cấu trúc ngữ pháp.",
                "bullets": gra_bullets,
                "sub_scores": sub_scores.get("grammatical_range_accuracy") or {},
            }
        )

        return out

    def _generate_paragraph_overview_structured(
        self,
        processed_text: Dict[str, Any],
        scores: Dict[str, Any],
        paragraph_feedback: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Build per-paragraph overview objects from:
        - processed_text.paragraphs
        - merged template + RAG paragraph_feedback

        Comments are currently mapped mainly to Task Response + Coherence & Cohesion.
        """
        paragraphs = processed_text.get("paragraphs", []) or []
        if not paragraphs:
            return []

        # Index overlay feedback by (paragraph_type, text) for quick lookup
        by_key: Dict[tuple[str, str], Dict[str, Any]] = {
            (p.get("paragraph_type"), p.get("text")): p for p in paragraph_feedback
        }

        total = len(paragraphs)
        out: List[Dict[str, Any]] = []

        for idx, para_text in enumerate(paragraphs):
            para_type = self._identify_paragraph_type(idx, total)
            fb = by_key.get((para_type, para_text), {}) or {}
            comments = fb.get("comments") or []
            rewrite = fb.get("rewrite_suggestion")
            cbc = fb.get("comments_by_criterion")

            comments_by_criterion: Dict[str, List[str]] = {}
            if isinstance(cbc, dict):
                for k in ("task_response", "coherence_cohesion", "lexical_resource", "grammatical_range_accuracy"):
                    v = cbc.get(k)
                    if isinstance(v, list):
                        comments_by_criterion[k] = v
            elif comments:
                # Fallback: surface the same comments under TR & CC
                comments_by_criterion["task_response"] = comments
                comments_by_criterion["coherence_cohesion"] = comments

            out.append(
                {
                    "index": idx,
                    "original_text": para_text,
                    "comments_by_criterion": comments_by_criterion,
                    "rewrite_suggestion": rewrite,
                }
            )

            # Silence unused variable in case we later want scores here
            _ = scores

        return out
