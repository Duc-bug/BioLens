# BioLens Vietnam — Nhận diện Thực vật & Nấm Dược liệu Việt Nam (3.570 Loài)

[![Dataset: VietMediSpecies2026](https://img.shields.io/badge/Dataset-VietMediSpecies2026%20(SciDB)-1E5631?style=flat-square)](https://www.scidb.cn/en/detail?dataSetId=d2e66ca3d73540739a39789d9b1cf989#p5)
[![Species: 3,570](https://img.shields.io/badge/Taxonomy-3,570%20Species%20(GBIF)-2D7A47?style=flat-square)](https://www.gbif.org/)
[![Images: 310,647](https://img.shields.io/badge/Full%20Dataset-310,647%20Images-1E5631?style=flat-square)](https://www.scidb.cn/en/detail?dataSetId=d2e66ca3d73540739a39789d9b1cf989#p5)
[![Backbone: BioCLIP 2](https://img.shields.io/badge/Backbone-BioCLIP%202%20(ViT--L%2F14)-0F4C81?style=flat-square)](https://huggingface.co/imageomics/bioclip-2)
[![Top-1 Accuracy](https://img.shields.io/badge/Top--1%20Accuracy-88.17%25-2E7D32?style=flat-square)](storage/reports/ml_benchmark_results.json)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](https://www.python.org/)
[![PyTorch CUDA FP16](https://img.shields.io/badge/PyTorch-CUDA%20FP16-EE4C2C?style=flat-square)](https://pytorch.org/)

Đồ án học phần **Học máy và Ứng dụng** (Khoa Công nghệ Thông tin, Trường Công nghệ Văn Lang, Trường Đại học Văn Lang).  
Hệ thống nhận diện qua ảnh và tra cứu thông tin thực vật, nấm dược liệu Việt Nam trên bộ dữ liệu **VietMediSpecies2026** (`3.570` loài có ảnh thực tế / `310.647` ảnh thực địa / `4.799` bản ghi chuẩn GBIF).

![Giao diện Web BioLens Vietnam](docs/results/web_ui_preview.png)

---

## 1. Tổng quan Hệ thống

**BioLens Vietnam** sử dụng duy nhất mô hình nền thị giác – ngôn ngữ sinh học **BioCLIP 2** (`hf-hub:imageomics/bioclip-2`, `ViT-L/14` @ `224×224`, đặc trưng `768` chiều, huấn luyện trên 214 triệu ảnh sinh vật `TreeOfLife-200M`) cho toàn bộ quy trình:

1. **Tiền xử lý ảnh & Chia cụm chống trùng lặp (`models/feature_extractor.py`, `models/ml_classifiers.py`)**:
   - Ảnh đầu vào được xoay đúng hướng theo EXIF, chuyển RGB, co giãn Bicubic cạnh ngắn (`235 px`), cắt tâm `224×224`, chuẩn hóa CLIP và hợp nhất 2 góc nhìn lật ngang (2-View Flip TTA, FP16).
   - Gom cụm các cặp ảnh cùng loài có độ tương đồng Cosine $\ge 0,95$ bằng Union-Find trước khi chia Train / Val / Test (`253.260` cụm độc lập, cô lập `77.419` ảnh trùng góc chiếm `24,92%`, bảo đảm `0` cặp trùng lặp nằm khác tập).
2. **Đầu phân loại triển khai chính thức `BioCLIP2TaxonomicClassifier` (`models/ml_classifiers.py`)**:
   - Nhánh dư `768 -> 1536 -> 768` với `Dropout(0,15 / 0,35)` (hệ số ghép dư `res_alpha` khởi tạo `0,0`, hội tụ về `-0,0436`).
   - Khởi tạo trọng số `3.570` lớp từ `0,35 × Text GBIF + 0,65 × Tâm cụm ảnh Train`.
   - Huấn luyện `100` epochs (`AdamW`, `CosineAnnealingLR`) kết hợp `Logit Adjustment` ($\tau = 0,50$ ở pha train), `Mixup` ($p = 0,30$), `Label Smoothing` ($0,06$) và `EMA` ($0,996$).
   - Tổng dung lượng gói trọng số triển khai trên Web chỉ **`25,40 MB`** (`bioclip2_classifier.pt` nặng `19,51 MB`).
3. **Bộ lọc ảnh kém chất lượng & ngoài miền OOD (`models/ood_filter.py`)**:
   - **Tầng 0**: kiểm tra độ nét Laplacian (`≥ 18,0`), độ sáng (`15 – 250`) và độ tương phản (`σ ≥ 7,5`).
   - **Tầng 1**: kết hợp kiểm định ngữ nghĩa Zero-Shot trên `11` câu mô tả miền sinh học của BioCLIP 2 và năng lượng chiếu PCA 64 chiều (`subspaceEnergy ≥ 0,62`).
   - **Tầng 2**: kiểm tra đồng thời ngưỡng Cosine cực đại theo chặn dưới $3,5\sigma$ của tập Validation (`≥ 0,7553`) và `MaxLogit ≥ 6,5`.
4. **Ứng dụng Web FastAPI & Kiểm soát An toàn Dược liệu (`backend/`, `frontend/`)**:
   - Giao diện tải ảnh / chụp Camera, tra cứu bách khoa `3.570` loài đối chiếu GBIF, POWO, Wikipedia Tiếng Việt.
   - Cơ sở dữ liệu `storage/catalog/nutraceutical_registry.json` phân định đủ `3.570` loài: `3.236` loài chỉ dùng làm thuốc chuyên khoa, `176` loài có độc tính cảnh báo cấm ăn uống, và `158` loài thuộc nhóm trà thảo mộc (`58`), gia vị (`56`), món ăn bồi bổ (`44`) với `70` loài đã có `87` công thức chi tiết.

![Sơ đồ luồng xử lý của BioLens Vietnam](docs/results/architecture_flowchart.png)

---

## 2. Kết quả Thực nghiệm (Tập Test chia cụm độc lập: `37.788` ảnh / `3.570` loài)

Dữ liệu `310.647` ảnh (`0` ảnh lỗi) được chia theo cụm tương đồng (`seed = 42`): **Train `235.505` ảnh**, **Validation `37.354` ảnh**, **Test `37.788` ảnh** (`0` cặp ảnh trùng góc rò rỉ giữa các tập). Nhật ký huấn luyện lưu tại [`storage/reports/train_bioclip2_fitlab.log`](storage/reports/train_bioclip2_fitlab.log) và kết quả JSON tại [`storage/reports/ml_benchmark_results.json`](storage/reports/ml_benchmark_results.json).

### 2.1. So sánh 4 phương pháp & Quá trình hội tụ (100 Epochs)

| Phương pháp | Top-1 (%) | Top-3 (%) | Top-5 (%) | Macro-F1 (%) | Weighted-F1 (%) | Train (s) | Độ trễ (ms/ảnh) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| BioCLIP 2 Zero-Shot (Text GBIF, 0 ảnh train) | 80,24 | 91,46 | 93,82 | 66,80 | 79,81 | 0,00 | **0,006** |
| Cosine Nearest Centroid | 78,80 | 89,73 | 92,10 | 71,30 | 79,22 | 0,25 | **0,006** |
| Weighted Cosine k-NN (`k = 21`) | 82,45 | 93,44 | 94,95 | 75,64 | 81,80 | 0,09 | 0,073 |
| **BioCLIP 2 Taxonomic Classifier (Chính)** | **88,17** | **95,07** | **96,23** | **81,74** | **87,85** | **474,85** | **0,006** |

Hàm mất mát giảm đều từ `1,8506` (Epoch 1) xuống `1,0500` (Epoch 100); Validation đạt đỉnh **`88,73%`** tại **Epoch `95`** (chênh `0,56` điểm % so với Test `88,17%`, không quá khớp).

![So sánh 4 phương pháp và đường cong hội tụ 100 epochs](docs/results/model_comparison.png)

### 2.2. Đánh giá đa quy mô tất định & Phân rã mật độ mẫu (Long-tail)

| Quy mô tập loài phổ biến (theo số lượng ảnh) | Số ảnh Test | Top-1 (%) | Top-3 (%) | Top-5 (%) | Weighted-F1 (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Top-50 loài | 765 | **95,95** | 99,22 | 99,61 | 95,98 |
| Top-100 loài | 1.546 | **95,99** | 98,90 | 99,42 | 95,95 |
| Top-500 loài | 8.437 | **93,64** | 97,74 | 98,58 | 93,56 |
| Toàn bộ 3.570 loài | 37.788 | **88,17** | 95,07 | 96,23 | 87,85 |

| Nhóm mật độ mẫu huấn luyện | Số loài | Số ảnh Test | Centroid Top-1 (%) | Classifier Top-1 (%) | Classifier Top-5 (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Nhiều ảnh (`≥ 90` ảnh/loài) | 2.118 | 33.369 | 79,72 | **89,23** | **96,80** |
| Trung bình (`30 – 89` ảnh/loài) | 531 | 3.184 | 74,34 | **84,20** | **93,62** |
| Ít ảnh (`< 30` ảnh/loài) | 921 | 1.235 | 65,43 | **69,88** | **87,61** |

![Đánh giá đa quy mô và phân rã nhóm mật độ mẫu](docs/results/multiscale_and_shots.png)

### 2.3. Phân cấp sinh học GBIF, Kiểm định OOD & Minh họa kết quả thực tế

| Bậc phân loại sinh học (GBIF) | Số lượng | Top-1 (%) | Top-5 (%) |
| :--- | :---: | :---: | :---: |
| Cấp Loài (Species) | 3.570 loài | 88,17 | 96,23 |
| Cấp Chi (Genus) | 1.698 chi | 92,15 | 96,88 |
| Cấp Họ (Family) | 338 họ | 94,41 | 98,12 |
| Cấp Giới (Kingdom) | 4 giới | 99,88 | 99,97 |

![Độ chính xác phân cấp sinh học 4 bậc](docs/results/hierarchical_taxonomy.png)

![Phân phối Cosine và đường cong ROC kiểm định OOD Tầng 2](docs/results/ood_evaluation.png)

![Minh họa trực quan 6 kết quả suy luận và lọc OOD thực tế](docs/results/qualitative_examples.png)

---

## 3. Hướng dẫn Cài đặt, Chạy Web & Huấn luyện lại

### 3.1. Cài đặt môi trường
```bash
git clone https://github.com/Duc-bug/BioLens.git
cd BioLens
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3.2. Chạy thử ứng dụng Web ngay (đã kèm sẵn trọng số BioCLIP 2)
Repo đã đính kèm sẵn trọng số `storage/checkpoints/bioclip2_classifier.pt` (`19,51 MB`), `cosine_prototypes.npz`, `ood_calibration.json` và danh mục tri thức `storage/catalog/`. Chỉ cần chạy:
```bash
python run_server.py
```
Mở trình duyệt tại `http://127.0.0.1:8000` (lần chạy đầu sẽ tự tải trọng số nền `imageomics/bioclip-2` từ HuggingFace Hub).

### 3.3. Huấn luyện lại từ đầu trên bộ ảnh gốc `VietMediSpecies2026`
1. Tải bộ dữ liệu gốc từ **Science Data Bank (SciDB)**:  
   https://www.scidb.cn/en/detail?dataSetId=d2e66ca3d73540739a39789d9b1cf989#p5
2. Giải nén thành thư mục chứa `VietMediSpecies2026_metadata_dataset.csv` và `3.570` thư mục loài, sau đó tạo file `.env` từ `.env.example` và trỏ biến `BIOLENS_DATASET_ROOT` tới thư mục dữ liệu.
3. Chạy lần lượt:
```bash
# Bước 1 (tùy chọn, đã có sẵn dataset_splits.json): quét thư mục loài
python scripts/01_build_catalog.py

# Bước 2: trích xuất vector đặc trưng BioCLIP 2 (768 chiều, GPU FP16)
python scripts/02_extract_features.py

# Bước 3: chia cụm chống trùng lặp, huấn luyện 100 epochs (Dropout 0.15/0.35) & hiệu chuẩn OOD
python scripts/03_train_and_evaluate.py
```

---

## 4. Cấu trúc Thư mục

```text
BioLens/
├── configs/settings.py                  # Cấu hình đường dẫn và tham số mô hình
├── dataset/                             # Xây dựng danh mục GBIF & quy tắc dược liệu
├── models/
│   ├── feature_extractor.py             # Trích xuất đặc trưng ảnh & văn bản BioCLIP 2 (768d)
│   ├── ml_classifiers.py                # Chia cụm chống trùng lặp, BioCLIP2TaxonomicClassifier & đánh giá
│   ├── ood_filter.py                    # Bộ lọc chất lượng ảnh & lọc ngoài miền 2 tầng
│   └── inference_engine.py              # Mô-đun suy luận thời gian thực
├── backend/                             # FastAPI REST API (14 endpoints /api)
├── frontend/                            # Giao diện Web nhận diện, tra cứu 3.570 loài & gợi ý dược thiện
├── scripts/                             # Kịch bản chuẩn bị dữ liệu, trích xuất và huấn luyện
├── docs/
│   ├── ARCHITECTURE.md
│   └── results/                         # Biểu đồ kết quả thực nghiệm & ảnh giao diện Web
├── storage/
│   ├── catalog/                         # Danh mục 3.570 loài, chia tập & quy tắc an toàn dược thiện
│   ├── checkpoints/                     # Trọng số BioCLIP2TaxonomicClassifier, tâm cụm & OOD (25,40 MB)
│   ├── embeddings/                      # Vector văn bản GBIF & metadata trích xuất
│   └── reports/                         # Kết quả benchmark JSON & nhật ký train trên GPU
├── requirements.txt
└── run_server.py
```
