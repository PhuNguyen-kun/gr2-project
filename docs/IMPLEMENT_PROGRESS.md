# Implementation Progress Tracker

Tracking tiến độ implement AI service cho IELTS Writing Scoring.

---

## 📊 Overall Progress

**Status**: 🟡 In Progress  
**Current Phase**: Phase 1.5 - Hybrid Rule-based + ML (AI service ready for FE/BE integration)  
**Started**: 2026-01-27

---

## ✅ Completed Tasks

- [x] Project structure setup
- [x] Docker setup và configuration
- [x] FastAPI app skeleton
- [x] Health check endpoint
- [x] Scoring endpoint skeleton

---

## 🚧 In Progress / Research

- [x] End-to-end testing with multi-paragraph essays (sample suite)
- [x] Add sub_scores (TR/CC/LR/GRA) aligned with EXAMPLE.md
- [x] Calibrate scoring rules (thresholds/weights) against EXAMPLE.md
- [ ] Improve feedback quality (RAG + Gemini)
- [x] Fine-tune overall band model (HF dataset)

## Calibration Notes (EXAMPLE.md)

- Target: TR/CC/LR/GRA ≈ 8.0, Overall ≈ 8.0
- Current: Overall 8.0 (TR 8.0, CC 8.0, LR 8.0, GRA 8.0)
- Known gaps:
  - Feedback is still template-based; RAG rewrite will come later.

## E2E Sample Suite

- Added: `ai4ielts-ai-service/data/samples/ielts_task2_samples.json`
- Added: `ai4ielts-ai-service/scripts/e2e_eval_samples.py`
- Result: 0/5 failures (bands within configured ranges)

## RAG + Gemini (Feedback)

- Added guideline docs: `ai4ielts-ai-service/data/ielts_guidelines/`
- Added TF-IDF retriever: `app/rag/retriever.py`
- Added Gemini RAG feedback generator: `app/rag/gemini_feedback.py`
- Integrated into `FeedbackGenerator` with template fallback
- Default: RAG runs on up to 2 highest-priority paragraphs to control latency (`RAG_MAX_PARAGRAPHS=2`)
- Hybrid behavior: template comments for all paragraphs + RAG overwrite for selected paragraphs (adds rewrite)

## Fine-tuning (HF overall band)

- Added dataset prep script: `ai4ielts-ai-service/scripts/prepare_hf_overall.py`
- Added training script: `ai4ielts-ai-service/scripts/train_overall_band.py`
- Updated model loader: `app/ml/model_loader.py` (overall band regression)
- Trained overall-band DistilBERT on HF dataset:
  - Train/val: ~8849/984 rows (overall band), DistilBERT `distilbert-base-uncased`
  - Final eval MAE ≈ 0.88 on validation set
  - Saved model to `ai4ielts-ai-service/data/models/overall_band`
- Integrated overall-band ML into `/api/v1/score` with:
  - Clamp to [0, 9], round to nearest 0.5
  - Under-length caps aligned with rule-based logic
  - Fallback to rule-based overall if ML load/predict fails

## Fine-tuning (HF per-criteria - research)

- Added per-criteria prep script: `ai4ielts-ai-service/scripts/prepare_hf_per_criteria.py`
- Parsed HF `evaluation` field into:
  - `band_tr`, `band_cc`, `band_lr`, `band_gra`, optional `band_overall_eval`
  - Saved 730 usable rows to `data/datasets/ielts_task2/processed_hf_per_criteria/per_criteria.csv`
- Added multi-output training script: `ai4ielts-ai-service/scripts/train_per_criteria_band.py`
- Trained DistilBERT multi-output (TR/CC/LR/GRA):
  - Final val MAE per criterion ≈ TR 1.30, CC 1.39, LR 1.41, GRA 1.55 (mean ≈ 1.41)
  - Saved model to `ai4ielts-ai-service/data/models/per_criteria_band`
- Current status: used for analysis/debug only; scoring API still exposes rule-based TR/CC/LR/GRA for stability in v1

---

## 📋 Phase 1: Rule-based MVP (Week 1-2)

### Module 1: Preprocessing ✅

- [x] Create skeleton
- [x] Implement text cleaning
- [x] Implement sentence segmentation
- [x] Implement tokenization
- [x] Implement paragraph detection
- [ ] Test với sample essays

### Module 2: Feature Extraction ✅

- [x] Create skeleton
- [x] Implement basic features (word count, sentence count)
- [x] Implement TR features (topic relevance, position statement, examples)
- [x] Implement CC features (linking words, paragraph structure, pronouns)
- [x] Implement LR features (vocabulary diversity, advanced vocab, word length)
- [x] Implement GRA features (sentence complexity, passive voice, conditionals)
- [ ] Test với sample essays

### Module 3: Grammar Error Detection ✅

- [x] Create GrammarChecker class
- [x] Integrate LanguageTool
- [x] Implement error detection
- [x] Implement error categorization (grammar vs spelling)
- [ ] Test với sample essays

### Module 4: Rule-based Scoring ✅

- [x] Create skeleton
- [x] Implement TR scoring rules (word count, topic relevance, position, examples)
- [x] Implement CC scoring rules (linking words, paragraph structure, cohesion)
- [x] Implement LR scoring rules (vocabulary diversity, advanced vocab, word length)
- [x] Implement GRA scoring rules (grammar errors, complexity, structures)
- [x] Implement overall band calculation
- [ ] Test với sample essays

### Module 5: Template-based Feedback ✅

- [x] Create skeleton
- [x] Create feedback templates
- [x] Implement paragraph feedback
- [x] Implement suggestions generation
- [x] Implement vocabulary feedback
- [x] Implement grammar structure feedback
- [ ] Test với sample essays

### Module 6: Integration ✅

- [x] Integrate all modules
- [x] Update scoring endpoint
- [x] Error handling
- [ ] End-to-end testing

---

## 📝 Notes

- Bắt đầu implement từ Preprocessing và Feature Extraction
- Test với sample essays sau mỗi module
- Document code và decisions

---

## 🎯 Next Steps (AI service)

1. Optional: further calibrate RAG + Gemini feedback templates based on real essays
2. Optional: experiment with using multi-output ML TR/CC/LR/GRA as an additional debug output
3. Keep `/api/v1/score` contract stable for FE/BE integration

---

**Last Updated**: 2026-01-29 - Added overall-band ML integration and per-criteria ML research; AI service ready for FE/BE integration.

## ✅ Completed Modules Summary

1. **Preprocessing**: Text cleaning, sentence segmentation, paragraph detection
2. **Feature Extraction**: Complete features for TR, CC, LR, GRA
3. **Grammar Checker**: LanguageTool integration with error categorization
4. **Rule-based Scoring**: Complete scoring logic for 4 criteria
5. **Template-based Feedback**: Paragraph feedback, suggestions, vocabulary, grammar
6. **Integration**: All modules integrated into scoring endpoint

## 🎯 Next Steps (Project-level)

1. FE: build scoring UI consuming `/api/v1/score`
2. BE: integrate Laravel backend as proxy/gateway to AI service
3. Iterate on UX and feedback quality based on user testing
