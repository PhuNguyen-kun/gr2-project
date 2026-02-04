# Train với GPU trên WSL2 (NVIDIA Container Toolkit)

## 1. Sửa nguồn apt bị lỗi (nếu đã chạy lệnh cũ)

File `/etc/apt/sources.list.d/nvidia-container-toolkit.list` có thể đang chứa HTML (404). Xóa hoặc ghi đè:

```bash
sudo rm -f /etc/apt/sources.list.d/nvidia-container-toolkit.list
```

## 2. Cài NVIDIA Container Toolkit (theo tài liệu chính thức)

Chạy lần lượt trong WSL2 (Ubuntu):

```bash
# Cài phụ thuộc
sudo apt-get update && sudo apt-get install -y --no-install-recommends curl gnupg2

# Thêm key và repo (dùng URL stable/deb mới)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# Cập nhật và cài toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Cấu hình Docker dùng NVIDIA runtime
sudo nvidia-ctk runtime configure --runtime=docker
```

## 3. Restart Docker

- Nếu dùng **Docker Desktop**: tắt rồi bật lại Docker Desktop.
- Nếu dùng **Docker Engine** trong WSL2: `sudo service docker restart`

## 4. Kiểm tra GPU trong container

```bash
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

Nếu thấy bảng GPU (GTX 1650) là đã ổn.

## 5. Train model v2 với GPU

**Cách 1 – `docker run` (dùng khi gặp lỗi "unknown flag: --gpus"):**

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

**Cách 2 – `docker compose run`:**

```bash
cd ai4ielts-ai-service
docker compose run --rm ai-train-gpu python scripts/train_multitask_overall_and_criteria.py \
  --input data/datasets/ielts_task2/processed_hf_multitask/multitask_overall_criteria_from_source.csv \
  --epochs 4 --lr 1.5e-5 --max-length 512 \
  --out-dir data/models/multitask_v2
```

**Lưu ý:** Trên Windows cần cài driver NVIDIA hỗ trợ WSL2 (mới nhất từ [NVIDIA Driver Downloads](https://www.nvidia.com/Download/index.aspx), chọn driver có “Windows Driver Type: WSL”).
