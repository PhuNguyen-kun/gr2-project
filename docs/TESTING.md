# TESTING – Sample essay and API response

---

## Đánh giá so với nhãn dataset (multitask CSV)

Để kiểm tra độ khớp giữa **hệ thống chấm** và **nhãn gốc** trong dataset đã fine-tune, dùng script:

```bash
# AI service phải đang chạy (vd. docker compose up -d), từ host:
cd ai4ielts-ai-service
python3 scripts/eval_multitask_from_dataset.py --row 0 --num 1

# Nhiều mẫu:
python3 scripts/eval_multitask_from_dataset.py --row 0 --num 5
```

Script đọc các dòng từ `data/datasets/ielts_task2/processed_hf_multitask/multitask_overall_criteria_from_source.csv`, gọi `POST /api/v1/score`, rồi so sánh **ground truth** (overall_score, task_response, coherence_cohesion, lexical_resource, grammatical_range) với **kết quả API** (overall_band, scores).

**Kết quả thử nhanh (3 mẫu):**

| Row | GT overall | Pred overall | Ghi chú                                       |
| --- | ---------- | ------------ | --------------------------------------------- |
| 0   | 7.5        | 7.0          | Thấp hơn 0.5; TR khớp, CC/LR/GRA thấp hơn 0.5 |
| 1   | 5.5        | 7.0          | **Cao hơn 1.5** — lệch lớn                    |
| 2   | 5.5        | 6.0          | Cao hơn 0.5; các tiêu chí đều cao hơn GT      |

**Kết luận:** Hệ thống có thể chấm **khác** với nhãn trong CSV fine-tune (cả khi bài lấy trực tiếp từ CSV đó). Nguyên nhân có thể gồm:

1. **Truncation** — model dùng `max_length=384` token; bài dài bị cắt, phần bị cắt có thể ảnh hưởng nhãn gốc.
2. **Generalization** — model không “học thuộc” từng mẫu; dropout / regularization khiến inference khác train.
3. **Làm tròn 0.5** — điểm raw được clip [0,9] rồi làm tròn, dễ lệch 0.5 so với nhãn.
4. **Underlength cap** — chỉ áp dụng khi &lt; 250 từ; các mẫu test trên đều đủ dài nên không bị cap.

Nên chạy eval trên nhiều dòng (vd. `--num 50`) và xem MAE / độ lệch theo từng tiêu chí để đánh giá mức độ ổn định so với dataset.

**Chế độ tóm tắt (nhanh, ít log):**

```bash
python3 scripts/eval_multitask_from_dataset.py --summary --row 0 --num 12
```

**Kết quả mẫu (12 bài từ dataset, tháng 1/2026):**

| Chỉ số                   | Giá trị                                                               |
| ------------------------ | --------------------------------------------------------------------- |
| **Overall band**         | MAE=0.75, exact=1/12, within ±0.5=7/12, max \|error\|=1.5, bias≈−0.08 |
| **Task Response**        | MAE=0.33, exact=6/12, within ±0.5=11/12                               |
| **Coherence & Cohesion** | MAE=0.67, exact=2/12, within ±0.5=8/12                                |
| **Lexical Resource**     | MAE=0.67, exact=1/12, within ±0.5=8/12                                |
| **Grammatical Range**    | MAE=0.63, exact=1/12, within ±0.5=9/12                                |

Nhận xét: TR ổn nhất (MAE thấp, nhiều mẫu trong ±0.5); overall và các tiêu chí còn lại lệch hơn, có vài mẫu lệch tới 1.0–1.5 band.

---

## Giảm MAE – Đề xuất giải pháp

Mục tiêu: giảm độ lệch giữa điểm dự đoán và nhãn dataset (MAE overall ~0.75 → mục tiêu &lt;0.5, nhiều mẫu within ±0.5).

### 1. Fine-tune thêm (ưu tiên cao)

- **Epochs / max_length:** Có thể thử **4 epochs**, **max_length 512**, lưu thành **model v2** để giữ v1 (rollback được). Learning rate **1.5e-5**.
- **Lệnh train model v2 (4 epoch, 512 token, lưu v2):**
  - **Trên GPU (WSL2 + GTX 1650, nhanh hơn nhiều):** Cần cài [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html) trong WSL2, rồi build và chạy:
    ```bash
    cd ai4ielts-ai-service
    docker compose build ai-train-gpu
    docker compose run --rm --gpus all ai-train-gpu python scripts/train_multitask_overall_and_criteria.py \
      --input data/datasets/ielts_task2/processed_hf_multitask/multitask_overall_criteria_from_source.csv \
      --epochs 4 --lr 1.5e-5 --max-length 512 \
      --out-dir data/models/multitask_v2
    ```
  - **Trên CPU (Docker, chậm ~vài giờ/epoch):**
    ```bash
    cd ai4ielts-ai-service
    docker compose run --rm ai-service python scripts/train_multitask_overall_and_criteria.py \
      --input data/datasets/ielts_task2/processed_hf_multitask/multitask_overall_criteria_from_source.csv \
      --epochs 4 --lr 1.5e-5 --max-length 512 \
      --out-dir data/models/multitask_v2
    ```
- **Sau khi train xong — dùng model v2:** Trong env của AI service (vd. `.env` hoặc docker), đặt:
  - `MULTITASK_MODEL_SUBDIR=multitask_v2`
  - `MULTITASK_MAX_LENGTH=512`
    Rồi restart service. (API đọc `MULTITASK_MAX_LENGTH` để inference đúng 512 token.) **Hiện tại dự án đã cấu hình dùng v2** (val MAE overall 0.815).
- **Rollback về model v1:** Đặt lại `MULTITASK_MODEL_SUBDIR=multitask_overall_and_criteria` (và có thể `MULTITASK_MAX_LENGTH=384` hoặc bỏ, mặc định 384). Restart service.
- **Không** train với `--out-dir` trùng thư mục v1 để tránh ghi đè; giữ v1 để rollback nếu v2 chưa ổn.

### 2. Calibration sau inference (ít thay đổi code)

- Trên một **validation set cố định** (hoặc hold-out từ dataset), fit hàm hiệu chỉnh đơn giản:
  - **Overall:** `pred_calibrated = clip(round_half(a * pred_overall + b), 0, 9)` với `a, b` tìm bằng grid/search để tối thiểu MAE vs GT.
  - Có thể làm tương tự cho từng tiêu chí (TR, CC, LR, GRA).
- Áp dụng bước này **sau** khi model đã predict, **trước** khi trả API (trong `score.py`). Cách này không cần train lại, chỉ cần có sẵn val set và vài trăm mẫu để fit.

### 3. Điều chỉnh loss / mục tiêu (tùy chọn)

- **Weighted loss:** Tăng trọng số cho overall hoặc các tiêu chí MAE cao (CC, LR, GRA) trong loss — cần sửa `Trainer` / custom `compute_loss` (theo từng head).
- **Ordinal regression:** Coi band là thứ bậc (0.5, 1.0, …, 9.0), dùng loss thứ bậc thay vì MSE — thường ổn định hơn với thang điểm rời rạc, nhưng phải đổi head và cách decode.

### 4. Kiểm tra đồng nhất train vs inference

- **Format input:** Train và API đều dùng `"Prompt:\n{topic}\n\nEssay:\n{essay}"` — giữ giống nhau.
- **Tokenizer:** Cùng `model-name` / cùng checkpoint đã lưu.
- **Làm tròn:** Inference đang clip [0,9] rồi round 0.5 — không cần đổi nếu đã nhất quán.

### Thứ tự thực hiện gợi ý

1. **Train model v2:** Chạy lệnh trên (4 epochs, max-length 512, out-dir `multitask_v2`), rồi cấu hình `MULTITASK_MODEL_SUBDIR=multitask_v2`, `MULTITASK_MAX_LENGTH=512` và restart service.
2. **Đo lại MAE:** Chạy `eval_multitask_from_dataset.py --summary --num 12` (hoặc 50) để so sánh với v1.
3. **Nếu v2 chưa ổn:** Rollback bằng cách đặt lại `MULTITASK_MODEL_SUBDIR=multitask_overall_and_criteria` (v1) và restart.
4. **Sau đó:** Nếu vẫn lệch, thêm **calibration** trên val set; hoặc cân nhắc **weighted loss / ordinal** nếu muốn tối ưu sâu hơn.
