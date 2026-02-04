# Dataset và Requirements cho Implementation

Tài liệu giải thích khi nào cần dataset và những gì cần cung cấp trong quá trình implement.

---

## 🤔 Khi nào cần Dataset?

### **Phase 1: Development MVP (Có thể không cần dataset ngay)**

**Có thể implement để test flow mà không cần dataset:**

1. ✅ **Preprocessing Module**
   - Không cần dataset
   - Chỉ cần test với sample essays

2. ✅ **Feature Extraction Module**
   - Không cần dataset
   - Implement các features dựa trên domain knowledge
   - Test với sample essays

3. ✅ **Grammar Error Detection**
   - Không cần dataset
   - Dùng LanguageTool (đã có sẵn rules)

4. ✅ **Rule-based Scoring (Development)**
   - Không cần dataset
   - Implement heuristic rules dựa trên IELTS band descriptors
   - Test với sample essays
   - **Lưu ý**: Chỉ để test flow, không đủ chính xác để demo

5. ✅ **Template-based Feedback**
   - Không cần dataset
   - Pre-defined templates

**→ Có thể implement để test flow mà không cần dataset!**

---

### **Phase 2: Demo MVP (CẦN dataset để fine-tune)**

**Để demo cho giáo viên, cần:**

1. ✅ **Fine-tuned ML Model**
   - **CẦN**: Dataset IELTS essays với band scores
   - **Lý do**: Rule-based không đủ chính xác để demo
   - **Khi nào**: Trước khi demo

2. ✅ **Hybrid Scoring**
   - Combine rule-based + fine-tuned model
   - **Lý do**: Cân bằng giữa accuracy và explainability

3. ✅ **Calibrated Scoring**
   - Validate với test set
   - **Lý do**: Đảm bảo scores hợp lý

**→ MVP để demo CẦN có fine-tuned model!**

---

### **Phase 2: ML Enhancement (CẦN dataset)**

**Cần dataset khi:**

1. ✅ **Fine-tune BERT/RoBERTa cho Scoring**
   - **Cần**: IELTS essays với band scores (hàng trăm đến hàng nghìn bài)
   - **Format**: `{essay_text, topic_text, overall_band, tr_score, cc_score, lr_score, gra_score}`
   - **Khi nào**: Sau khi MVP rule-based đã hoạt động tốt

2. ✅ **Calibrate Scoring Rules**
   - **Cần**: Sample essays với band scores để validate rules
   - **Khi nào**: Để điều chỉnh rule-based scoring cho chính xác hơn

3. ✅ **Evaluate Model Performance**
   - **Cần**: Test set với band scores
   - **Khi nào**: Để so sánh rule-based vs ML model

---

## 📋 Dataset Requirements

### **Cho Fine-tuning Scoring Model:**

**Minimum:**

- **200-500 essays** với overall band scores
- **Format**: CSV/JSON với columns:
  ```json
  {
    "essay_text": "...",
    "topic_text": "...",
    "overall_band": 7.5,
    "tr": 7.5,
    "cc": 7.5,
    "lr": 7.5,
    "gra": 7.5
  }
  ```

**Ideal:**

- **1000+ essays** với band scores
- **Balanced distribution**: Essays ở các band khác nhau (5.0-9.0)
- **4 tiêu chí scores**: TR, CC, LR, GRA (không chỉ overall)

**Nguồn dataset:**

- Kaggle: "IELTS essay dataset"
- IELTS websites: Sample essays với band scores
- Tự thu thập: Từ IELTS practice tests
- **Hoặc**: Tạo synthetic data từ sample essays + assign band scores

**Lưu ý — Sub-scores (rubric chi tiết):**

- Dataset hiện tại (Hugging Face / processed multitask) chỉ có **band** (overall + 4 tiêu chí TR, CC, LR, GRA). **Không có** nhãn chi tiết (các rubric con). Nguồn examiner thường chỉ chấm band, không chấm từng rubric con.
- **sub_scores** trong API do **rule-based Scorer** tính từ features (không train). Khi dùng ML cho band, API áp dụng **ML-Anchored Scaling**: scale sub_scores rule-based theo từng tiêu chí sao cho trung bình mỗi nhóm ≈ điểm ML, đảm bảo band và sub_scores nhất quán. Nếu sau này có dataset có nhãn sub_scores (rubric chi tiết), có thể train thêm model multi-output cho sub_scores.

---

### **Cho RAG Knowledge Base:**

**Cần:**

- **IELTS Writing guidelines** (official band descriptors)
- **Sample essays** với feedback chi tiết
- **Tips và best practices** về IELTS Writing

**Format**: Text files hoặc documents

- `data/ielts_guidelines/band_descriptors.txt`
- `data/ielts_guidelines/tips.txt`
- `data/ielts_guidelines/sample_feedback.txt`

**→ Có thể tự collect từ IELTS official websites**

---

## 🛠️ Những gì cần cung cấp trong quá trình Implement?

### **1. Cho Preprocessing & Feature Extraction**

**Cần:**

- ✅ Sample essays để test (có thể tự tạo)
- ✅ IELTS band descriptors để hiểu features cần extract
- ❌ Không cần dataset có band scores

**Có thể cung cấp:**

- Sample essays mẫu (nếu có)
- IELTS guidelines (nếu có)

---

### **2. Cho Scoring Module**

**Rule-based Scoring:**

- ✅ IELTS band descriptors (có thể tìm online)
- ✅ Sample essays để test (có thể tự tạo)
- ❌ Không cần dataset có band scores ngay

**ML Scoring (sau này):**

- ✅ Dataset với band scores (cần sau khi MVP xong)

---

### **3. Cho Feedback Generation**

**Template-based:**

- ✅ IELTS guidelines để viết templates
- ❌ Không cần dataset

**RAG với Gemini:**

- ✅ IELTS guidelines documents (cần collect)
- ✅ Sample feedback examples (optional)
- ❌ Không cần dataset essays

---

### **4. Cho Grammar Error Detection**

**LanguageTool:**

- ✅ Không cần gì thêm (đã có sẵn)
- ✅ Sample essays để test (có thể tự tạo)

---

## 📅 Timeline & Workflow

### **Option A: Development First (Rule-based → Fine-tune)**

**Week 1-2: Development MVP (Rule-based để test flow)**

```
Day 1-2: Preprocessing + Feature Extraction
  → Cần: Sample essays để test (tự tạo được)
  → Không cần: Dataset với band scores

Day 3-4: Grammar Error Detection
  → Cần: Sample essays với lỗi (tự tạo được)
  → Không cần: Dataset

Day 5-6: Rule-based Scoring
  → Cần: IELTS band descriptors (tìm online được)
  → Không cần: Dataset với band scores
  → Mục đích: Test flow, không phải để demo

Day 7-8: Template-based Feedback
  → Cần: IELTS guidelines (tìm online được)
  → Không cần: Dataset

Day 9-10: Integration & Testing
  → Cần: Sample essays để test end-to-end
  → Không cần: Dataset với band scores
```

**Week 3-4: Fine-tune cho Demo MVP**

```
Day 11-12: Collect Dataset
  → Cần: IELTS essays với band scores (200-500+ essays)
  → Format: CSV/JSON

Day 13-14: Fine-tune Model
  → Cần: Dataset đã collect
  → Train BERT/RoBERTa
  → Validate với test set

Day 15-16: Hybrid Scoring
  → Cần: Dataset để evaluate
  → Combine rule-based + ML
  → Calibrate weights

Day 17-18: RAG Setup
  → Cần: IELTS guidelines documents
  → Setup knowledge base với Gemini

Day 19-20: Testing & Optimization
  → Cần: Test set với band scores
  → Evaluate và optimize
  → Prepare cho demo
```

---

### **Option B: Fine-tune Ngay (Nếu có dataset sẵn)**

**Week 1-2: Implement Core + Fine-tune**

```
Day 1-3: Preprocessing + Feature Extraction + Grammar Detection
  → Implement core modules

Day 4-5: Collect/Prepare Dataset
  → Format dataset cho training

Day 6-8: Fine-tune Model
  → Train BERT/RoBERTa ngay
  → Validate

Day 9-10: Hybrid Scoring + Integration
  → Combine rule-based + ML
  → Test end-to-end
```

**Week 3-4: Enhance & Polish**

```
Day 11-14: RAG Setup + Feedback Generation
  → Setup Gemini RAG
  → Improve feedback quality

Day 15-18: Testing & Optimization
  → Evaluate với test set
  → Calibrate scoring
  → Improve accuracy

Day 19-20: Prepare Demo
  → Create demo scenarios
  → Documentation
  → Presentation
```

---

## 🎯 Recommendation cho Demo MVP

### **Chiến lược đề xuất:**

**1. Implement Rule-based trước (1-2 tuần)**

- ✅ Test flow và integration
- ✅ Validate logic
- ✅ Fix bugs sớm
- ⚠️ Không đủ chính xác để demo

**2. Fine-tune Model sau (1-2 tuần)**

- ✅ Cần dataset (200-500+ essays)
- ✅ Train model
- ✅ Hybrid với rule-based
- ✅ Đủ chính xác để demo

**3. RAG Setup (song song)**

- ✅ Setup Gemini RAG
- ✅ Improve feedback quality
- ✅ Enhance demo experience

**→ Tổng thời gian: 3-4 tuần để có Demo MVP**

---

## 🎯 Recommendation

### **Cho Demo MVP (cần độ chính xác tốt):**

**Option 1: Implement Rule-based trước (Recommended)**

1. ✅ **Week 1-2: Implement rule-based** (test flow, không cần dataset)
   - Preprocessing, Features, Grammar Detection
   - Rule-based scoring
   - Template feedback
   - **Mục đích**: Test flow, fix bugs sớm

2. ✅ **Week 3-4: Fine-tune model** (cần dataset)
   - Collect dataset (200-500+ essays)
   - Fine-tune BERT/RoBERTa
   - Hybrid scoring
   - RAG setup
   - **Mục đích**: Độ chính xác tốt để demo

**→ Ưu điểm**: Test flow sớm, fix bugs trước khi train model

---

**Option 2: Fine-tune ngay (Nếu có dataset sẵn)**

1. ✅ **Week 1-2: Implement core + Fine-tune**
   - Implement core modules
   - Fine-tune model ngay (nếu có dataset)
   - Hybrid scoring

2. ✅ **Week 3-4: Enhance & Polish**
   - RAG setup
   - Testing & optimization
   - Prepare demo

**→ Ưu điểm**: Nhanh hơn nếu có dataset sẵn

---

### **Quyết định:**

**Nếu bạn có dataset sẵn:**

- → Fine-tune ngay (Option 2)

**Nếu bạn chưa có dataset:**

- → Implement rule-based trước (Option 1)
- → Collect dataset song song
- → Fine-tune sau khi có dataset

---

## 📝 Checklist cho bạn

### **Cần cung cấp NGAY:**

- [ ] **Gemini API Key** ✅ (đã có)
- [ ] **Sample essays** để test (có thể tự tạo)
- [ ] **IELTS guidelines** (có thể tìm online)

### **Cần cung cấp SAU (cho ML enhancement):**

- [ ] **Dataset IELTS essays** với band scores (200-1000+ essays)
- [ ] **IELTS guidelines documents** cho RAG knowledge base
- [ ] **Test set** để evaluate model

---

## 💡 Tips

1. **Bắt đầu implement MVP trước**: Không cần đợi dataset
2. **Collect dataset song song**: Trong lúc implement MVP, có thể bắt đầu collect dataset
3. **Test với sample essays**: Tự tạo sample essays để test các modules
4. **Iterate**: Implement → Test → Improve → Repeat

---

## 🚀 Next Steps

### **Nếu bạn có dataset sẵn:**

1. ✅ **Bắt đầu implement core modules** (Preprocessing, Features, Grammar)
2. ✅ **Fine-tune model ngay** với dataset
3. ✅ **Hybrid scoring** (rule-based + ML)
4. ✅ **RAG setup** với Gemini
5. ✅ **Test và optimize** cho demo

### **Nếu bạn chưa có dataset:**

1. ✅ **Bắt đầu implement rule-based** (test flow)
2. ✅ **Collect dataset** song song (200-500+ essays)
3. ✅ **Fine-tune model** sau khi có dataset
4. ✅ **Hybrid scoring** và optimize
5. ✅ **RAG setup** với Gemini
6. ✅ **Test và prepare** cho demo

---

## 💡 Kết luận

**Cho Demo MVP:**

- ✅ **CẦN fine-tuned model** để có độ chính xác tốt
- ✅ **Có thể implement rule-based trước** để test flow (nếu chưa có dataset)
- ✅ **Fine-tune sau** khi có dataset
- ✅ **Hoặc fine-tune ngay** nếu có dataset sẵn

**→ Quyết định dựa trên: Bạn đã có dataset chưa?**
