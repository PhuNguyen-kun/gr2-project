# Đề cương slide thuyết trình bảo vệ – IELTS Writing Task 2

Gợi ý nội dung từng slide để làm PowerPoint/Google Slides. Có thể gộp hoặc tách slide tùy thời lượng (vd. 10–15 phút).

---

## Gợi ý thời lượng

| Phần                            | Số slide gợi ý   | Thời gian ước lượng |
| ------------------------------- | ---------------- | ------------------- |
| Mở đầu + Vấn đề + Mục tiêu      | 3–4              | 1–2 phút            |
| Kiến trúc hệ thống              | 2–3              | 2 phút              |
| Giải pháp kỹ thuật (AI service) | 4–5              | 3–4 phút            |
| Mô hình ML & đánh giá           | 2–3              | 2 phút              |
| Kết quả & Demo                  | 1–2              | 1–2 phút            |
| Kết luận & Hướng phát triển     | 1–2              | 1 phút              |
| **Tổng**                        | **~15–20 slide** | **~10–15 phút**     |

---

## 1. Slide mở đầu (1 slide)

**Tiêu đề:** Hệ thống chấm điểm tự động IELTS Writing Task 2 (AI4IELTS)

**Nội dung gợi ý:**

- Tên đồ án
- Sinh viên thực hiện, GVHD
- Trường / Khoa / Niên khóa
- Ngày bảo vệ

**Ghi chú:** Slide đơn giản, có logo trường nếu cần.

---

## 2. Vấn đề / Động lực (1–2 slide)

**Slide 2a – Vấn đề**

- **Tiêu đề:** Vấn đề và động lực
- **Nội dung:**
  - Chấm Writing thủ công tốn thời gian, khó nhất quán.
  - Thí sinh cần phản hồi nhanh theo đúng 4 tiêu chí IELTS (TR, CC, LR, GRA).
  - Cần hệ thống vừa cho điểm tổng (overall band) vừa cho feedback chi tiết theo tiêu chí và theo đoạn.

**Slide 2b – Mục tiêu đồ án (có thể gộp với 2a)**

- **Tiêu đề:** Mục tiêu
- **Nội dung:**
  - Xây dựng hệ thống chấm IELTS Task 2 tự động: overall band + 4 tiêu chí.
  - Kết hợp rule-based (giải thích được) và ML (fine-tune DistilBERT multi-task).
  - Cung cấp feedback theo tiêu chí và theo đoạn (template + RAG/Gemini).
  - Có giao diện web (Vue) và backend proxy (Laravel) gọi AI service.

---

## 3. Kiến trúc hệ thống (2–3 slide)

**Slide 3a – Tổng quan kiến trúc**

- **Tiêu đề:** Kiến trúc hệ thống (Monorepo)
- **Nội dung:** Sơ đồ 3 tầng:
  - **Frontend (Vue 3 + Element Plus):** Nhập đề + bài viết, hiển thị band, criterion feedback, paragraph upgrade.
  - **Backend (Laravel 12):** Proxy, nhận request từ frontend, gọi AI service.
  - **AI Service (FastAPI, Python):** Chấm điểm (rule + ML), tạo feedback, trả API.
- **Luồng:** User → Frontend → Backend → `POST /api/v1/score` → AI Service → JSON (overall_band, scores, feedback, …) → Frontend hiển thị.

**Slide 3b – Công nghệ sử dụng**

- **Tiêu đề:** Công nghệ
- **Bảng hoặc bullet:**
  - AI Service: FastAPI, Python, PyTorch, Transformers (DistilBERT), LanguageTool, RAG + Gemini.
  - Backend: Laravel 12, PHP.
  - Frontend: Vue 3, Element Plus, TypeScript.
  - ML: DistilBERT fine-tuned multi-task (5 output regression).

---

## 4. Luồng chấm điểm trong AI Service (2 slide)

**Slide 4a – Pipeline chấm điểm**

- **Tiêu đề:** Luồng xử lý chấm điểm (AI Service)
- **Sơ đồ / bước:**
  1. Preprocessing (chuẩn hóa văn bản).
  2. Feature extraction (đặc trưng cho TR, CC, LR, GRA).
  3. Grammar check (LanguageTool).
  4. Rule-based scoring (điểm + sub_scores).
  5. ML override: nếu có model multi-task → ghi đè 4 tiêu chí bằng ML.
  6. **Overall band** = trung bình 4 tiêu chí (làm tròn 0.5) + underlength cap _(không dùng output “overall” của model)_.
  7. Scale sub_scores theo band ML.
  8. Feedback (template + RAG/Gemini).

**Slide 4b – Underlength cap**

- **Tiêu đề:** Giới hạn điểm khi thiếu từ (Underlength cap)
- **Nội dung:** IELTS Task 2 yêu cầu ≥ 250 từ.
  - &lt; 180 từ → overall tối đa 6.0
  - &lt; 220 từ → overall tối đa 6.5
  - &lt; 250 từ → overall tối đa 7.0
  - ≥ 250 từ → không giới hạn.

---

## 5. Mô hình ML (2 slide)

**Slide 5a – Multi-task DistilBERT**

- **Tiêu đề:** Mô hình ML – Multi-task DistilBERT
- **Nội dung:**
  - Base: `distilbert-base-uncased`.
  - Kiến trúc: Sequence classification, **5 output** (regression): overall, TR, CC, LR, GRA.
  - Đầu vào: `"Prompt:\n{topic}\n\nEssay:\n{essay}"` (thống nhất train & inference).
  - Đầu ra: 5 số thực → clip [0, 9], làm tròn 0.5.
  - **Lưu ý:** Hệ thống **chỉ dùng 4 tiêu chí** để tính overall (trung bình 4 tiêu chí); không dùng head “overall” của model.

**Slide 5b – Train & dữ liệu**

- **Tiêu đề:** Huấn luyện và dữ liệu
- **Nội dung:**
  - Dataset: CSV từ nguồn Hugging Face / Kaggle, có cột: text, topic, overall_score, task_response, coherence_cohesion, lexical_resource, grammatical_range.
  - Script: `train_multitask_overall_and_criteria.py` (Transformers Trainer, MSE loss, MAE metrics).
  - Model: 4 epochs, max_length 512, lr 1.5e-5; val MAE overall 0.815, mean 0.883 (checkpoint tốt nhất).
  - Train GPU: Docker + NVIDIA Container Toolkit (WSL2, GTX 1650); ~4 giờ cho 4 epochs.

---

## 6. Rule-based & Feedback (1–2 slide)

**Slide 6a – Rule-based và sub_scores**

- **Tiêu đề:** Rule-based Scorer và sub_scores
- **Nội dung:**
  - Scorer dựa trên features (số từ, relevance, linking words, TTR, độ phức tạp câu, …) và lỗi ngữ pháp.
  - Mỗi tiêu chí có nhiều sub_scores (vd. relevance_to_prompt, clarity_of_position, logical_organization).
  - Khi dùng ML: band theo tiêu chí từ ML; sub_scores rule-based được **scale theo band** để không vượt quá band và nhất quán với criterion feedback.

**Slide 6b – Feedback (Template + RAG/Gemini)**

- **Tiêu đề:** Tạo phản hồi (Feedback)
- **Nội dung:**
  - **Suggestions:** Rule-based theo band và features (số từ, relevance, linking words, lỗi ngữ pháp, …).
  - **Paragraph feedback:** Template (intro/body/conclusion); nếu bật RAG thì gọi Gemini → comments + rewrite_suggestion theo đoạn.
  - **Criterion feedback:** RAG (Gemini) hoặc template: tóm tắt + bullets tiếng Việt + sub_scores cho từng tiêu chí.
  - **Paragraph overview:** Danh sách đoạn kèm comments theo tiêu chí và gợi ý nâng cấp đoạn cho UI.

---

## 7. Đánh giá và kết quả (1–2 slide)

**Khi nói “đánh giá kết quả” trong bảo vệ, cần nêu rõ:**

1. **Đánh giá cái gì?**  
   Độ khớp giữa **điểm do hệ thống chấm** (overall + 4 tiêu chí) với **nhãn có sẵn** (ground truth trong dataset). Mục tiêu: xem model/hệ thống có “chấm đúng” so với nhãn hay không.

2. **Đánh giá bằng gì?**
   - **MAE (Mean Absolute Error):** sai lệch trung bình (band); càng thấp càng tốt.
   - **Exact match:** tỉ lệ mẫu dự đoán đúng bằng nhãn.
   - **Within ±0.5:** tỉ lệ mẫu lệch không quá 0.5 band (chấp nhận được với IELTS).

3. **Trên slide nên trình bày số liệu gì?**  
   Bảng **Val MAE** (overall 0.815; TR, CC, LR, GRA; mean 0.883) — chứng tỏ model học được trên validation set. Có thể bổ sung eval qua API (`eval_multitask_from_dataset.py --summary`) nếu muốn thể hiện chất lượng end-to-end.

4. **Kết luận ngắn khi thuyết trình:**  
   “Model đạt val MAE overall ~0.82; tiêu chí CC khó nhất (MAE ~0.99). Sai lệch trung bình dưới 1 band, phù hợp để hỗ trợ chấm; có thể cải thiện thêm bằng calibration hoặc thêm dữ liệu.” (Chỉ trình bày kết quả của model đang dùng, không nhắc model cũ.)

---

**Slide 7a – Cách đánh giá**

- **Tiêu đề:** Đánh giá so với nhãn dataset
- **Nội dung:**
  - Script: `eval_multitask_from_dataset.py` — đọc bài từ CSV, gọi API chấm, so sánh với ground truth.
  - Metric: MAE từng tiêu chí và overall; exact match; within ±0.5.
  - Val set trong quá trình train: MAE từng kỳ (epoch) trên validation.

**Slide 7b – Kết quả đánh giá (Val MAE)**

- **Tiêu đề:** Kết quả đánh giá
- **Bảng – Val MAE (checkpoint tốt nhất; train 4 epochs, max_length 512, GPU):**

| Chỉ số               | Val MAE   | Ghi chú  |
| -------------------- | --------- | -------- |
| Overall              | **0.815** |          |
| Task Response        | 0.853     |          |
| Coherence & Cohesion | 0.990     | Cao nhất |
| Lexical Resource     | 0.864     |          |
| Grammatical Range    | 0.894     |          |
| **Mean (5 output)**  | **0.883** |          |

- **Nhận xét:** Model train trên dataset CSV (4 epochs, 512 token); val MAE overall 0.815, mean 0.883. Sai lệch trung bình dưới 1 band; tiêu chí CC khó nhất (MAE ~0.99). Có thể bổ sung eval qua API (`eval_multitask_from_dataset.py --summary`) trên nhiều mẫu nếu cần.

---

## 8. Demo / Giao diện (1 slide, tùy chọn)

- **Tiêu đề:** Demo hệ thống
- **Nội dung:** 1–2 ảnh màn hình: form nhập đề + bài, màn hình kết quả (band, 4 tiêu chí, criterion feedback, paragraph overview). Hoặc link video demo ngắn.

---

## 9. Kết luận và hướng phát triển (1 slide)

- **Tiêu đề:** Kết luận và hướng phát triển
- **Kết luận:**
  - Đã xây dựng hệ thống chấm IELTS Task 2: rule-based + ML multi-task, overall = trung bình 4 tiêu chí + underlength cap.
  - Feedback theo tiêu chí và theo đoạn (template + RAG/Gemini).
  - Đã train model multi-task (4 epochs, max_length 512, GPU); val MAE overall 0.815.
- **Hướng phát triển:**
  - Eval API trên nhiều mẫu; calibration trên validation set nếu cần.
  - Tinh chỉnh RAG/Gemini feedback theo phản hồi người dùng.
  - Mở rộng dataset, thử ordinal regression hoặc weighted loss.

---

## 10. Slide cảm ơn (1 slide)

- **Tiêu đề:** Cảm ơn thầy/cô và hội đồng
- **Nội dung:** Câu cảm ơn ngắn + “Sẵn sàng trả lời câu hỏi”.

---

## Checklist trước khi thuyết trình

- [ ] Sơ đồ kiến trúc rõ (Frontend ↔ Backend ↔ AI Service).
- [ ] Nhấn mạnh: **overall = trung bình 4 tiêu chí (làm tròn 0.5) + underlength cap**, không dùng output “overall” của model.
- [ ] Có số liệu MAE: val overall 0.815, mean 0.883; bảng Val MAE trong slide 7b.
- [ ] Nêu được vai trò rule-based vs ML và Template vs RAG/Gemini.
- [ ] Chuẩn bị trả lời: tại sao không dùng head overall, underlength cap là gì, sub_scores dùng để làm gì, đánh giá model thế nào (xem `docs/LEARNING_FOR_DEFENSE.md` mục 11).

---

_Tài liệu tham chiếu: `docs/LEARNING_FOR_DEFENSE.md`, `docs/TESTING.md`, `docs/GPU_TRAINING_WSL.md`._
