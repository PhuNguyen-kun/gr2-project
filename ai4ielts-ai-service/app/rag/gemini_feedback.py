from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List

import google.generativeai as genai

from app.rag.retriever import TfidfRetriever


class GeminiFeedbackRag:
    """
    RAG-based feedback generator using:
    - Local guideline retrieval (TF-IDF)
    - Gemini for generation
    """

    def __init__(
        self,
        docs_glob: str = "data/ielts_guidelines/*.txt",
        model_name: str = "models/gemini-2.5-flash",
        k: int = 4,
    ):
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")

        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", model_name).strip() or model_name
        self.model = genai.GenerativeModel(model_name)
        self.retriever = TfidfRetriever(docs_glob=docs_glob)
        self.k = k

    def generate_paragraph_feedback(
        self,
        paragraph_text: str,
        paragraph_type: str,
        scores: Dict[str, Any],
        sub_scores: Dict[str, Any],
        grammar_errors: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        query = self._build_query(paragraph_text, paragraph_type, scores, sub_scores, grammar_errors)
        chunks = self.retriever.retrieve(query, k=self.k)
        context = "\n\n".join([f"[{c.doc_id}] {c.text}" for c in chunks])

        prompt = self._build_prompt(
            paragraph_text=paragraph_text,
            paragraph_type=paragraph_type,
            scores=scores,
            sub_scores=sub_scores,
            grammar_errors=grammar_errors,
            context=context,
        )

        try:
            resp = self.model.generate_content(prompt)
            text = getattr(resp, "text", "") or ""
            parsed = self._extract_json(text)
            return parsed
        except Exception:
            # Caller should fallback to templates if this fails.
            return {"comments": [], "rewrite_suggestion": None}

    def _build_query(
        self,
        paragraph_text: str,
        paragraph_type: str,
        scores: Dict[str, Any],
        sub_scores: Dict[str, Any],
        grammar_errors: List[Dict[str, Any]],
    ) -> str:
        return (
            f"IELTS Writing feedback {paragraph_type}. "
            f"Scores: {scores}. Sub-scores: {sub_scores}. "
            f"Grammar errors: {len(grammar_errors)}. "
            f"Paragraph: {paragraph_text[:300]}"
        )

    def _build_prompt(
        self,
        paragraph_text: str,
        paragraph_type: str,
        scores: Dict[str, Any],
        sub_scores: Dict[str, Any],
        grammar_errors: List[Dict[str, Any]],
        context: str,
    ) -> str:
        errors_brief = [
            {"message": e.get("message"), "replacements": e.get("replacements"), "category": e.get("category")}
            for e in (grammar_errors or [])[:5]
        ]

        return f"""
You are an IELTS Writing Task 2 examiner. Use the provided guidelines as grounding.

GUIDELINES (retrieved):
{context}

TASK:
Given the paragraph below, return feedback as STRICT JSON only (no markdown fences).

Paragraph type: {paragraph_type}
Paragraph text:
\"\"\"{paragraph_text}\"\"\"

Overall scores (bands):
{json.dumps(scores, ensure_ascii=False)}

Sub-scores:
{json.dumps(sub_scores, ensure_ascii=False)}

Detected grammar issues (brief):
{json.dumps(errors_brief, ensure_ascii=False)}

OUTPUT JSON SCHEMA:
{{
  \"comments\": [\"...\", \"...\"],
  \"rewrite_suggestion\": \"...\",
  \"comments_by_criterion\": {{
    \"task_response\": [\"...\"],
    \"coherence_cohesion\": [\"...\"],
    \"lexical_resource\": [\"...\"],
    \"grammatical_range_accuracy\": [\"...\"]
  }}
}}

Rules:
- Keep feedback concise and actionable.
- Do not invent errors if none are provided.
- rewrite_suggestion: MUST be the improved paragraph IN ENGLISH (same language as the original essay). Do NOT translate the rewrite to Vietnamese. Keep meaning consistent with the original; fix grammar/vocabulary only.
- comments and comments_by_criterion: MUST be in Vietnamese only.
- comments_by_criterion: MUST have exactly 4 keys (task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy), each an array of 1–3 short comments in Vietnamese for this paragraph. Do not omit any key.
- Always return both rewrite_suggestion (English) and comments_by_criterion (Vietnamese) for every paragraph.
- Return JSON only.
""".strip()

    def generate_criterion_feedback(
        self,
        scores: Dict[str, Any],
        sub_scores: Dict[str, Any],
    ) -> List[Dict[str, Any]] | None:
        """
        Generate per-criterion feedback (TR, CC, LR, GRA) in Vietnamese with summary + bullets.
        Returns list of 4 dicts with keys: criterion, band, summary, bullets, sub_scores.
        Returns None on failure so caller can fallback to template.
        """
        query = (
            "IELTS Writing Task 2 band descriptors Task Response Coherence Cohesion "
            "Lexical Resource Grammatical Range and Accuracy"
        )
        chunks = self.retriever.retrieve(query, k=self.k)
        context = "\n\n".join([f"[{c.doc_id}] {c.text}" for c in chunks])

        prompt = f"""
You are an IELTS Writing Task 2 examiner. Use the guidelines below as grounding.

GUIDELINES:
{context}

TASK:
Return STRICT JSON only (no markdown). One object with key "criteria" = array of exactly 4 objects, in this order: task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy.

Current band scores:
{json.dumps(scores, ensure_ascii=False)}

Sub-scores (optional detail):
{json.dumps(sub_scores, ensure_ascii=False)}

Each criterion object must have:
- "criterion": one of "task_response", "coherence_cohesion", "lexical_resource", "grammatical_range_accuracy"
- "band": number (from scores above)
- "summary": string, 1–2 sentences in Vietnamese explaining this criterion for this essay (like band descriptor explanation)
- "bullets": array of strings in Vietnamese (strengths/weaknesses). When mentioning a sub-score use a short Vietnamese label, e.g. "Rõ ràng quan điểm: 8" or "Liên quan đến đề bài: 7.5". Do NOT use raw keys like clarity_of_position or relevance_to_prompt in the bullet text.
- "sub_scores": object (optional) with string keys and number values, e.g. {{ "relevance_to_prompt": 8 }}

Example summary style: "Bài viết trả lời trực tiếp và đầy đủ câu hỏi của đề bài, thể hiện rõ quan điểm xuyên suốt. Các ý tưởng được trình bày hợp lý và có cấu trúc mạch lạc."

Output JSON only:
{{ "criteria": [ {{ "criterion": "task_response", "band": 7, "summary": "...", "bullets": ["..."], "sub_scores": {{}} }}, ... ] }}
""".strip()

        try:
            resp = self.model.generate_content(prompt)
            text = getattr(resp, "text", "") or ""
            data = self._extract_criterion_json(text, scores)
            return data
        except Exception:
            return None

    def _extract_criterion_json(
        self, text: str, scores: Dict[str, Any]
    ) -> List[Dict[str, Any]] | None:
        text = text.strip()
        text = re.sub(r"^```(json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
        m = re.search(r"\{[\s\S]*\}", text)
        if not m:
            return None
        try:
            data = json.loads(m.group(0))
        except Exception:
            return None
        criteria = data.get("criteria") if isinstance(data.get("criteria"), list) else None
        if not criteria or len(criteria) != 4:
            return None
        out: List[Dict[str, Any]] = []
        keys = ["task_response", "coherence_cohesion", "lexical_resource", "grammatical_range_accuracy"]
        for i, key in enumerate(keys):
            c = criteria[i] if i < len(criteria) else {}
            if not isinstance(c, dict):
                return None
            c = dict(c)
            c["criterion"] = key
            band = c.get("band")
            if band is None and isinstance(scores, dict) and key in scores:
                band = scores[key]
            c["band"] = float(band) if band is not None else 0.0
            c["summary"] = c.get("summary") or ""
            c["bullets"] = c.get("bullets") if isinstance(c.get("bullets"), list) else []
            c["sub_scores"] = c.get("sub_scores") if isinstance(c.get("sub_scores"), dict) else {}
            out.append(c)
        return out

    def _extract_json(self, text: str) -> Dict[str, Any]:
        # Try to find a JSON object in the output.
        text = text.strip()
        text = re.sub(r"^```(json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()

        m = re.search(r"\{[\s\S]*\}", text)
        if not m:
            return {"comments": [], "rewrite_suggestion": None}

        raw = m.group(0)
        try:
            data = json.loads(raw)
        except Exception:
            return {"comments": [], "rewrite_suggestion": None}

        if not isinstance(data, dict):
            return {"comments": [], "rewrite_suggestion": None}

        comments = data.get("comments") if isinstance(data.get("comments"), list) else []
        rewrite = data.get("rewrite_suggestion")
        if rewrite is not None and not isinstance(rewrite, str):
            rewrite = None
        comments_by_criterion = data.get("comments_by_criterion")
        if not isinstance(comments_by_criterion, dict):
            comments_by_criterion = None
        return {
            "comments": comments,
            "rewrite_suggestion": rewrite,
            "comments_by_criterion": comments_by_criterion,
        }

