# Học dự án IELTS Writing Task 2 – Chuẩn bị bảo vệ

Tài liệu tóm tắt kiến trúc, luồng xử lý và các điểm quan trọng để trả lời khi bảo vệ đồ án.

---

## 1. Tổng quan kiến trúc (Monorepo)

Dự án gồm **3 thành phần**:

| Thành phần              | Công nghệ            | Vai trò                                                     |
| ----------------------- | -------------------- | ----------------------------------------------------------- |
| **ai4ielts-ai-service** | FastAPI, Python      | Chấm điểm (ML + rule), tạo feedback (RAG + Gemini), trả API |
| **ai4ielts-backend**    | Laravel 12           | Proxy gọi AI service, xử lý request từ frontend             |
| **ai4ielts-frontend**   | Vue 3 + Element Plus | Hiển thị band, criterion feedback, paragraph upgrade        |

**Luồng tổng quát:** User nhập essay + topic trên frontend → Backend gọi AI service `POST /api/v1/score` → AI service trả overall band, 4 tiêu chí (TR/CC/LR/GRA), sub_scores, feedback, paragraph overview → Frontend hiển thị.

---

## 2. Luồng chấm điểm trong AI service (`score.py`)

Khi có request chấm bài, AI service thực hiện **theo thứ tự**:

1. **Preprocessing** – Chuẩn hóa văn bản (Preprocessor).
2. **Feature extraction** – Trích đặc trưng cho 4 tiêu chí: word count, topic relevance, linking words, TTR, complexity, v.v. (FeatureExtractor).
3. **Grammar check** – Phát hiện lỗi ngữ pháp (GrammarChecker).
4. **Scoring (rule-based)** – Scorer tính điểm dựa trên features + grammar; tạo `overall_band`, 4 criterion scores, `sub_scores`.
5. **ML override (nếu có multi-task model)** – Nếu load được model multi-task:
   - Gọi `predict_multitask(topic, essay, max_length)`.
   - **Ghi đè** 4 tiêu chí (TR, CC, LR, GRA) bằng output ML.
   - **Overall band KHÔNG dùng output “overall” của model** mà tính: **trung bình 4 tiêu chí** → làm tròn 0.5 → áp dụng **underlength cap**.
6. **Scale sub_scores** – Sub_scores (rule-based) được scale theo “anchor” là điểm ML từng tiêu chí, để không vượt quá band.
7. **Feedback** – FeedbackGenerator tạo suggestions, paragraph feedback, criterion feedback, paragraph overview (template + RAG/Gemini nếu bật).

**Điểm quan trọng khi bảo vệ:**

- **Overall = trung bình 4 tiêu chí (làm tròn 0.5) + underlength cap**; không dùng head “overall” của model.
- Model multi-task có 5 output (overall, TR, CC, LR, GRA) nhưng API chỉ dùng 4 tiêu chí để tính overall.

---

## 3. Underlength cap (giới hạn điểm khi thiếu từ)

IELTS Task 2 yêu cầu **≥ 250 từ**. Hệ thống áp dụng cap nhất quán ở cả rule-based và khi dùng ML:

- **&lt; 180 từ:** overall ≤ 6.0
- **&lt; 220 từ:** overall ≤ 6.5
- **&lt; 250 từ:** overall ≤ 7.0
- **≥ 250 từ:** không cap.

Code: `_apply_underlength_cap(overall, word_count)` trong `score.py`.

---

## 4. Model ML: Multi-task DistilBERT

- **Kiến trúc:** `AutoModelForSequenceClassification` (Transformers), **num_labels=5**, **problem_type="regression"**.
- **Base:** `distilbert-base-uncased`.
- **Đầu vào:** một chuỗi `"Prompt:\n{topic}\n\nEssay:\n{essay}"` (giống train và inference).
- **Đầu ra:** 5 số thực (overall, TR, CC, LR, GRA). Inference clip [0, 9] rồi làm tròn 0.5.

**Train:**

- Script: `scripts/train_multitask_overall_and_criteria.py`.
- Data: CSV có cột `text`, `topic`, `overall_score`, `task_response`, `coherence_cohesion`, `lexical_resource`, `grammatical_range`.
- Format text: `build_text(topic, essay)` = `"Prompt:\n{topic}\n\nEssay:\n{essay}"`.
- Loss: MSE (mặc định regression). Metric: MAE từng chiều (overall, TR, CC, LR, GRA) và `mae_mean`.
- Model v1: `multitask_overall_and_criteria`, thường dùng `max_length=384`. Model v2 (đề xuất): `multitask_v2`, 4 epochs, lr 1.5e-5, max_length 512.

**Inference (model_loader.py):**

- `predict_multitask(topic_text, essay_text, max_length)` trả dict 5 key; giá trị đã clip và round 0.5.
- `MULTITASK_MAX_LENGTH` phải khớp với lúc train (vd. 512 cho v2).

---

## 5. Rule-based Scorer và sub_scores

- **Scorer** (`app/nlp/scoring.py`): Từ features + grammar tính điểm cho từng tiêu chí và nhiều **sub_scores** (vd. relevance_to_prompt, clarity_of_position, logical_organization, …).
- Khi **dùng ML**: điểm theo tiêu chí là từ ML; sub_scores (rule-based) được **scale theo anchor** là điểm ML để trung bình sub_scores ≈ band và không vượt band (`_scale_subscores_to_anchor` trong `score.py`).
- Frontend nhận **criterion_feedback** (summary, bullets, sub_scores) và **paragraph_overview** (comments theo đoạn, rewrite_suggestion).

---

## 6. Feedback: Template + RAG + Gemini

- **FeedbackGenerator** (`app/nlp/feedback.py`):
  - **Suggestions:** rule-based theo band và features (số từ, relevance, position, linking words, TTR, lỗi ngữ pháp, …).
  - **Paragraph feedback:** template (theo loại intro/body/conclusion); nếu bật RAG thì gọi **Gemini** để có comments + rewrite_suggestion theo đoạn, merge vào template.
  - **Criterion feedback:** Nếu có RAG (Gemini) → `_rag.generate_criterion_feedback(scores, sub_scores)` (tóm tắt + bullets tiếng Việt); không thì dùng template `_generate_criterion_feedback_structured`.
  - **Paragraph overview:** Danh sách đoạn kèm comments_by_criterion và rewrite_suggestion cho UI.
- **Sub_score labels:** Raw key (snake_case) được thay bằng nhãn tiếng Việt (vd. `clarity_of_position` → "Rõ ràng quan điểm") trong bullets.

---

## 7. Đánh giá MAE và script eval

- **Script:** `scripts/eval_multitask_from_dataset.py`.
- **Cách dùng:** Đọc một số dòng từ CSV dataset (vd. `multitask_overall_criteria_from_source.csv`), gọi `POST /api/v1/score` với (essay, topic) của từng dòng, so sánh **ground truth** (overall_score, task_response, …) với **kết quả API**.
- **Chế độ:** `--summary` in MAE, exact match, within ±0.5 theo từng tiêu chí và overall.
- **Kết quả mẫu (12 bài):** Overall MAE ~0.75; TR tốt nhất (MAE ~0.33); CC/LR/GRA ~0.63–0.67. Overall phụ thuộc vào 4 tiêu chí nên cần học đều để giảm MAE overall.

**Nguyên nhân lệch so với nhãn (có thể nêu khi bảo vệ):**

- Truncation (max_length 384/512), generalization/dropout, làm tròn 0.5, underlength cap (nếu bài ngắn).

---

## 8. Giảm MAE – Đề xuất trong dự án

- **Train lại model v2:** Cùng CSV, **4 epochs**, **max_length 512**, **lr 1.5e-5**, lưu vào `multitask_v2` (giữ v1 để rollback).
- **Sau khi train:** Set `MULTITASK_MODEL_SUBDIR=multitask_v2`, `MULTITASK_MAX_LENGTH=512`, restart AI service.
- **Rollback:** `MULTITASK_MODEL_SUBDIR=multitask_overall_and_criteria`, `MULTITASK_MAX_LENGTH=384` (hoặc bỏ).
- Các hướng khác: calibration (linear a\*pred+b trên val set), weighted loss, ordinal regression (xem `docs/TESTING.md`).

---

## 9. Train bằng GPU (WSL2, GTX 1650)

- **Docker:** `Dockerfile.train.gpu`, service `ai-train-gpu` trong docker-compose.
- **Cài đặt:** NVIDIA driver (WSL2), NVIDIA Container Toolkit trong WSL2 (chi tiết `docs/GPU_TRAINING_WSL.md`).
- **Lệnh train (khi `docker compose run --gpus` lỗi thì dùng `docker run`):**
  ```bash
  cd ai4ielts-ai-service
  docker run --rm --gpus all \
    -v "$(pwd):/app" -v "$(pwd)/data/models:/app/data/models" \
    --env-file .env -e MODEL_PATH=/app/data/models \
    ai4ielts-ai-train-gpu python scripts/train_multitask_overall_and_criteria.py \
    --input data/datasets/ielts_task2/processed_hf_multitask/multitask_overall_criteria_from_source.csv \
    --epochs 4 --lr 1.5e-5 --max-length 512 \
    --out-dir data/models/multitask_v2
  ```
- Build image: `docker compose build ai-train-gpu`.

---

## 10. File quan trọng cần nhớ

| File                                              | Nội dung chính                                                                                                                                  |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `app/api/routes/score.py`                         | Luồng chấm: preprocess → features → grammar → rule score → ML override (nếu có) → overall = avg(4 criteria) + cap → scale sub_scores → feedback |
| `app/nlp/feedback.py`                             | Template + RAG/Gemini: suggestions, paragraph feedback, criterion feedback, paragraph overview                                                  |
| `app/nlp/scoring.py`                              | Rule-based scorer, sub_scores, aggregate                                                                                                        |
| `app/ml/model_loader.py`                          | Load multi-task model, `predict_multitask`, format input "Prompt:\n...\n\nEssay:\n..."                                                          |
| `scripts/train_multitask_overall_and_criteria.py` | Train 5-output regression, build_text, MAE metrics                                                                                              |
| `scripts/eval_multitask_from_dataset.py`          | So sánh API vs ground truth CSV, MAE/summary                                                                                                    |
| `docs/TESTING.md`                                 | Eval, MAE mẫu, đề xuất giảm MAE, calibration                                                                                                    |
| `docs/GPU_TRAINING_WSL.md`                        | Cài NVIDIA Container Toolkit, lệnh docker train GPU                                                                                             |

---

## 11. Câu hỏi có thể gặp khi bảo vệ

1. **Tại sao overall band không dùng output “overall” của model?**  
   Theo quy ước IELTS, overall là trung bình 4 tiêu chí. Dùng trung bình 4 đầu ra giúp nhất quán với band descriptors và tránh lệch nếu một head (overall) học kém.

2. **Underlength cap là gì?**  
   Giới hạn điểm tối đa khi bài dưới 250 từ (180/220/250 tương ứng 6.0/6.5/7.0) để phù hợp yêu cầu đề.

3. **Sub_scores dùng để làm gì?**  
   Chi tiết hóa từng khía cạnh trong mỗi tiêu chí (vd. relevance, position, linking words). Khi dùng ML, sub_scores rule-based được scale theo band ML để không mâu thuẫn với band hiển thị.

4. **RAG/Gemini trong feedback làm gì?**  
   Tạo feedback theo đoạn (comments, rewrite_suggestion) và criterion feedback (tóm tắt + bullets) bằng LLM, merge với template khi không có hoặc lỗi.

5. **Đánh giá model thế nào?**  
   So sánh điểm API với nhãn trong dataset bằng script eval (MAE, exact, within ±0.5). Cải thiện bằng train v2 (epochs, max_length, lr) và có thể calibration/weighted loss.

6. **Train trên GPU thế nào?**  
   Dùng Docker image có CUDA, NVIDIA Container Toolkit, `docker run --gpus all` (hoặc compose) với volume mount data/models và env MODEL_PATH; script train giống CPU, chỉ khác thời gian chạy.

---

Chúc bạn bảo vệ tốt.
