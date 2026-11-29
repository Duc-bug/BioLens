# Tài liệu Kiến trúc Hệ thống & Cơ sở Toán học — BioLens Vietnam

Tài liệu này mô tả luồng xử lý đầu-cuối, các công thức toán học của mô hình nền sinh học **BioCLIP 2**, đầu phân loại tinh chỉnh **`BioCLIP2TaxonomicClassifier`**, **Bộ lọc từ chối ảnh ngoài miền 2 tầng (`TwoStageOODFilter`)** và **Mô-đun gợi ý dược thiện có kiểm soát an toàn** trong dự án **BioLens Vietnam**.

---

## 1. Sơ đồ Luồng Xử lý Tổng thể

```mermaid
flowchart TD
    A["Ảnh đầu vào (Camera WebRTC / Upload File)"] --> B["Tầng 0: Chất lượng ảnh (Độ nét Laplacian >= 18,0, Độ sáng 15-250, Tương phản >= 7,5)"]
    B -- "Ảnh quá mờ / tối / lóa" --> R0["Từ chối nhận diện (Trả thông báo chất lượng ảnh)"]
    B -- "Đạt chuẩn" --> C["Mô hình nền BioCLIP 2 (ViT-L/14 @ 224x224, 2-View Flip TTA, FP16)"]
    C --> D1["Vector đặc trưng ảnh chuẩn hóa L2: x (768 chiều)"]
    C --> D2["Xác suất ngữ nghĩa Zero-Shot trên 11 câu mô tả miền"]
    D1 --> E["Tầng 1: Ngữ nghĩa Zero-Shot & Năng lượng PCA 64D (subspaceEnergy >= 0,62)"]
    D2 --> E
    E -- "Phát hiện người, thiết bị, động vật, giao diện, đồ vật" --> R1["Từ chối nhận diện (Ngoài miền thực vật / nấm)"]
    E -- "Hợp lệ" --> F["Tầng 2: Cosine tâm cụm >= 0,7553 (chặn dưới 3,5-sigma) & MaxLogit >= 6,5"]
    F -- "Không đạt ngưỡng" --> R2["Từ chối nhận diện (Không đủ độ khớp hình thái)"]
    F -- "Đạt ngưỡng" --> G["Đầu phân loại BioCLIP2TaxonomicClassifier (Top-1: 88,17% | Top-5: 96,23%)"]
    G --> H["Tra cứu Hồ sơ Thực vật học 7 mục & Kiểm soát an toàn Dược thiện (3.570 loài)"]
```

---

## 2. Biểu diễn Đa phương thức trên BioCLIP 2 (`models/feature_extractor.py`)

### 2.1. Biểu diễn hình ảnh 2 góc nhìn (`768` chiều)
Ảnh $I$ được xoay theo thẻ EXIF, chuyển sang RGB, co giãn Bicubic cạnh ngắn về $\text{round}(224 \times 1,05) = 235$ pixel, cắt tâm $224 \times 224$ và chuẩn hóa theo trung bình, độ lệch chuẩn CLIP. Với ảnh gốc $I$ và ảnh lật ngang $\tilde{I}$:

$$\mathbf{f}_1 = \text{norm}_2(f_{\text{img}}(I)), \quad \mathbf{f}_2 = \text{norm}_2(f_{\text{img}}(\tilde{I})), \quad \mathbf{x} = \text{norm}_2(\mathbf{f}_1 + \mathbf{f}_2) \in \mathbb{R}^{768}$$

### 2.2. Biểu diễn văn bản phân cấp GBIF (`3570 × 768`)
Với mỗi loài $c \in \{1, \dots, 3570\}$, Text Encoder của BioCLIP 2 mã hóa câu phân cấp đầy đủ (`"a photo of <Kingdom> <Class> <Order> <Family> <Genus> <CanonicalName>"`) thành $\mathbf{e}_{1,c}$ và câu ngắn (`"a photo of <CanonicalName>"`) thành $\mathbf{e}_{2,c}$:

$$\mathbf{t}_c = \text{norm}_2(0,65\,\mathbf{e}_{1,c} + 0,35\,\mathbf{e}_{2,c}) \in \mathbb{R}^{768}$$

---

## 3. Chia cụm chống trùng lặp & Đầu phân loại `BioCLIP2TaxonomicClassifier` (`models/ml_classifiers.py`)

- **Chia tập theo cụm ảnh tương đồng (`Cosine >= 0,95`):** Trong từng loài, các cặp ảnh chụp trùng góc được gom thành cùng một cụm bằng Union-Find (`253.260` cụm độc lập, cô lập `77.419` ảnh chiếm `24,92%`) rồi chia nguyên cụm vào Train / Val / Test (`0` cặp trùng lặp nằm khác tập).
- **Nhánh dư tinh chỉnh đặc trưng:** `Dropout(0,15) -> Linear(768, 1536) -> BatchNorm1d -> GELU -> Dropout(0,35) -> Linear(1536, 768) -> BatchNorm1d` tạo $\Delta(\mathbf{x})$:

$$\mathbf{z} = \text{norm}_2(\mathbf{x} + \alpha\,\Delta(\mathbf{x})), \quad \alpha_0 = 0,0 \text{ (hội tụ tại } \alpha = -0,0436\text{)}$$

- **Khởi tạo ma trận trọng số lớp kết hợp văn bản GBIF và tâm cụm ảnh huấn luyện $\mathbf{C}$:**

$$\mathbf{W}_0 = \text{norm}_2(0,35\,\mathbf{T} + 0,65\,\mathbf{C}) \in \mathbb{R}^{3570 \times 768}$$

- **Hàm mất mát lúc huấn luyện (100 epochs, AdamW `wd = 3,5e-4`, Logit Adjustment $\tau = 0,50$, Label Smoothing $0,06$, Feature Mixup $p = 0,30$, EMA $0,996$):**

$$\ell_c^{\text{train}}(\mathbf{x}) = 26,0 \cdot \mathbf{z}^\top \text{norm}_2(\mathbf{w}_c) + 0,50 \log(\pi_c + 10^{-8})$$

- **Điểm số lúc suy luận:** $\ell_c^{\text{infer}}(\mathbf{x}) = 26,0 \cdot \mathbf{z}^\top \text{norm}_2(\mathbf{w}_c)$ (trên giao diện Web chia hệ số nhiệt độ $1,4$ trước Softmax).

---

## 4. Tóm tắt Kết quả Thực nghiệm (`storage/reports/ml_benchmark_results.json`)

- **Bộ dữ liệu `VietMediSpecies2026`:** `310.647` ảnh hợp lệ / `3.570` loài (chia cụm chống trùng lặp: `Train: 235.505`, `Val: 37.354`, `Test: 37.788`, `0` cặp rò rỉ).
- **Kết quả trên tập Test (`37.788` ảnh):**
  - `BioCLIP 2 Zero-Shot (Text Prompt)`: Top-1 `80,24%` | Top-5 `93,82%` | Weighted-F1 `79,81%`.
  - `Cosine Nearest Centroid`: Top-1 `78,80%` | Top-5 `92,10%` | Weighted-F1 `79,22%`.
  - `Weighted Cosine k-NN (k = 21)`: Top-1 `82,45%` | Top-5 `94,95%` | Weighted-F1 `81,80%`.
  - **`BioCLIP 2 Taxonomic Classifier` (Mô hình triển khai):** Top-1 **`88,17%`** | Top-3 **`95,07%`** | Top-5 **`96,23%`** | Macro-F1 **`81,74%`** | Weighted-F1 **`87,85%`** | Độ trễ đầu phân loại **`0,006 ms/ảnh`** (tổng gói trọng số `25,40 MB`).
- **Phân định an toàn `nutraceutical_registry.json` (`3.570` loài):** `MEDICINAL_ONLY: 3.236`, `TOXIC_FORBIDDEN: 176`, `BEVERAGE_INFUSION: 58`, `SPICE_AROMATIC: 56`, `CULINARY_TONIC: 44` (`70` loài có `87` công thức định lượng chi tiết).
