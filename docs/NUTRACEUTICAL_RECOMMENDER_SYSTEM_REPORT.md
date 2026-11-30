# BÁO CÁO KỸ THUẬT: HỆ THỐNG GỢI Ý DƯỢC THIỆN & TRÀ DƯỠNG SINH (BIOLENS NUTRACEUTICAL RECOMMENDER)

**Dự án:** BioLens Vietnam — Nhận diện Thực vật và Nấm Dược liệu Việt Nam Quy mô Lớn  
**Bộ dữ liệu:** `VietMediSpecies2026` — **3.570 loài thực vật và nấm có ảnh thực tế / 310.647 ảnh thực địa / 4.799 bản ghi chuẩn GBIF**  

---

## TÓM TẮT (ABSTRACT)

Báo cáo này mô tả thiết kế và cài đặt module **"Gợi ý Dược thiện & Trà Dưỡng sinh" (Safe-Constrained Nutraceutical & Functional Diet Recommender System)** tích hợp trực tiếp vào hệ thống BioLens. Module kết hợp giữa **Thị giác Máy tính (Computer Vision)**, **Dược học Cổ truyền (Pharmacognosy)** và nguyên lý **Dược thực đồng nguyên (Medicine and Food Homology - MFH)** trên toàn bộ **3.570 loài thực vật và nấm dược liệu Việt Nam**. 

Hệ thống hoạt động theo cơ chế bảo vệ an toàn 4 tầng (4-Tier Safety Architecture), chặn gợi ý chế biến đối với **176 loài thảo mộc và nấm có độc**, phân loại **158 loài thuộc nhóm thực phẩm/trà/gia vị** cùng **3.236 loài chỉ dùng làm thuốc chuyên khoa**, cá nhân hóa theo **12 nhóm triệu chứng sức khỏe** và kiểm soát các cặp cấm kỵ tương tác giữa thảo dược và thực phẩm.

---

## 1. BỐI CẢNH & ĐỘNG LỰC NGHIÊN CỨU (BACKGROUND & MOTIVATION)

### 1.1. Triết lý "Dược Thực Đồng Nguyên" (Food as Medicine)
Từ ngàn đời nay trong nền Y học Cổ truyền Á Đông và Y học Dân gian Việt Nam, ranh giới giữa "Vị thuốc" và "Thức ăn" luôn có sự giao thoa mật thiết. Nhiều loài thảo mộc quen thuộc như *Sâm bố chính, Đinh lăng, Củ mài (Hoài sơn), Ý dĩ, Hạt sen, Hoa cúc, Ngải cứu, Lá lốt* vừa là vị thuốc bồi bổ, vừa là nguyên liệu ẩm thực tạo nên các món canh tiềm, cháo dưỡng sinh và trà thảo mộc có giá trị phục hồi thể trạng cao.

### 1.2. Thách thức Cốt tử: Nguy cơ Ngộ độc & Tương tác Kỵ Ẩm thực
Tuy nhiên, việc đưa thảo dược vào ẩm thực tiềm ẩn những rủi ro nghiêm trọng:
1. **Nguy cơ ngộ độc chết người do nhầm lẫn hình thái:** Rất nhiều loài cây chứa độc tố hủy diệt (*Lá ngón, Trúc đào, Cà độc dược, Ba đậu, Mướp sát*) có hình thái hoa lá rất giống cây thuốc hoặc rau ăn. Một hệ thống AI nếu chỉ gợi ý món ăn mà thiếu cơ chế kiểm định độc tính sẽ dẫn đến hậu quả chết người.
2. **Hiện tượng Tương tác kỵ giữa Thảo dược & Thực phẩm (Food-Herb Incompatibility):** Theo dược lý phương Đông và tương tác hóa học hiện đại, một số thảo dược kỵ tuyệt đối với thực phẩm nhất định (ví dụ: *Nhân sâm kỵ Củ cải trắng và Trà đặc; Hà thủ ô kỵ Tỏi, Hành và Tiêu đen; Ba kích kỵ Thịt gà*).
3. **Mâu thuẫn Thể trạng (Constitution Conflict):** Người thể trạng *Tỳ Vị Hư Hàn* (hay lạnh bụng, tiêu chảy) nếu uống các loại trà đại hàn kéo dài sẽ làm suy kiệt dương khí; ngược lại người *Âm hư hỏa vượng* nếu dùng canh hầm đại nhiệt sẽ bốc hỏa, tăng huyết áp.

---

## 2. KIẾN TRÚC HỆ THỐNG 4 TẦNG (4-TIER ARCHITECTURE)

```
                            [Ảnh Chụp / Query Người Dùng]
                                          │
                                          ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│  TẦNG 1: BỘ LỌC AN TOÀN ĐỘC TÍNH NGHIÊM NGẶT (STRICT TOXICITY GATEKEEPER)        │
│  - Đối chiếu toàn bộ danh mục với 16 chi có độc và từ điển độc tính              │
│  - Phát hiện 176 loài có độc -> HIỂN THỊ CẢNH BÁO ĐỎ & KHÔNG SINH GỢI Ý          │
└─────────────────────────────────────────┬────────────────────────────────────────┘
                                          │ (Chỉ cho phép loài An toàn đi tiếp)
                                          ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│  TẦNG 2: PHÂN CẤP DƯỢC THỰC ĐỒNG NGUYÊN (MFH TAXONOMY CLASSIFICATION)           │
│  - CULINARY_TONIC: Canh hầm, súp tiềm, cháo dưỡng sinh (44 loài)                 │
│  - BEVERAGE_INFUSION: Trà thảo mộc, nước hãm giải nhiệt (58 loài)                │
│  - SPICE_AROMATIC: Gia vị & thảo mộc thơm (56 loài)                              │
│  - MEDICINAL_ONLY: Thuốc điều trị chuyên khoa có kiểm soát (3.236 loài)          │
└─────────────────────────────────────────┬────────────────────────────────────────┘
                                          │
                                          ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│  TẦNG 3: ENGINE GỢI Ý ĐA MỤC TIÊU & TỐI ƯU CÔNG THỨC (FORMULATION SYNTHESIS)    │
│  - Khớp nối 12 Thể trạng sức khỏe (Mất ngủ, Nóng trong, Bổ khí huyết, Tiêu hóa...)│
│  - Ghép cặp Thực phẩm phối ngũ (Gà ác, Bồ câu, Sườn heo, Táo đỏ, Kỷ tử...)       │
│  - Ràng buộc ma trận cấm kỵ (Hard Constraint Enforcement)                       │
│  - Định lượng chính xác: Gam khô (g) / Gam tươi (g), thời gian đun (phút)       │
└─────────────────────────────────────────┬────────────────────────────────────────┘
                                          │
                                          ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│  TẦNG 4: TÍCH HỢP RESTFUL FASTAPI & GIAO DIỆN WEB TƯƠNG TÁC THỜI GIAN THỰC       │
│  - Tích hợp 1-click khi nhận diện ảnh: Trả kèm gợi ý ẩm thực ngay trong kết quả  │
│  - Tab chuyên biệt "Bếp Dược Thiện & Trà" với bộ lọc thể trạng trực quan        │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. THỐNG KÊ TOÀN DIỆN TRÊN BỘ DỮ LIỆU VIETMEDISPECIES2026 (3,570 LOÀI)

Sau khi chạy script xây dựng danh mục (`scripts/build_nutraceutical_registry.py`), toàn bộ 3.570 loài được phân vào 5 nhóm:

| Phân hạng Ẩm thực & Dược tính | Mã định danh hệ thống | Số lượng loài | Tỷ lệ (%) | Ý nghĩa Ứng dụng Thực tiễn |
| :--- | :--- | :---: | :---: | :--- |
| **Cực độc / Nguy hiểm cấm ăn uống** | `TOXIC_FORBIDDEN` | **176** | 4,9% | Bị chặn tuyệt đối. Khi nhận diện ra loài này, hệ thống hiển thị cảnh báo ngộ độc màu đỏ. |
| **Dược liệu Chuyên khoa** | `MEDICINAL_ONLY` | **3.236** | 90,6% | Chỉ dùng làm thuốc theo chỉ định chuyên môn, không gợi ý dùng ẩm thực đại trà. |
| **Trà Thảo mộc & Giải nhiệt** | `BEVERAGE_INFUSION` | **58** | 1,6% | Hoa, lá, thảo mộc dùng hãm trà hỗ trợ thanh nhiệt, an thần. |
| **Gia vị & Thảo mộc Thơm** | `SPICE_AROMATIC` | **56** | 1,6% | Chứa tinh dầu tự nhiên, dùng làm gia vị thực phẩm. |
| **Dược thực đồng nguyên (Canh/Cháo)** | `CULINARY_TONIC` | **44** | 1,2% | Thảo dược dùng nấu canh hầm, cháo dưỡng sinh. |
| **TỔNG CỘNG** | — | **3.570** | **100,0%** | **Toàn bộ 3.570 loài đã được phân nhóm kiểm soát an toàn.** |

> **Lưu ý:** Trong 158 loài thuộc nhóm thực phẩm/trà/gia vị, hiện có 70 loài đã có công thức chế biến chi tiết và 88 loài còn lại đang tiếp tục bổ sung.

---

## 4. MA TRẬN 12 THỂ TRẠNG SỨC KHỎE ĐÔNG Y ĐƯỢC CHUẨN HÓA

Hệ thống tích hợp thuật toán ánh xạ ngữ nghĩa đa chiều (`map_health_goals`), phân loại nhu cầu người dùng thành 12 nhánh chuyên sâu:

1. **`an_than_ngu_ngon`:** Dưỡng tâm an thần, trị mất ngủ, giảm căng thẳng suy nhược thần kinh (Hạt sen, Táo đỏ, Long nhãn, Lạc tiên...).
2. **`thanh_nhiet_giai_doc`:** Mát gan, trị nhiệt miệng, mụn nhọt, táo bón (Đậu xanh, Bột sắn dây, Mướp đắng, Kim ngân hoa...).
3. **`kien_ty_tieu_hoa`:** Kiện tỳ ích vị, trị đầy bụng, khó tiêu, tỳ vị hư hàn (Củ mài/Hoài sơn, Ý dĩ, Gừng tươi...).
4. **`bo_khi_duong_huyet`:** Bổ khí huyết, phục hồi thể lực sau ốm dậy, sau sinh (Gà ác, Chim bồ câu, Sâm bố chính, Đẳng sâm...).
5. **`khu_phong_xuong_khop`:** Khu phong tán hàn, giảm đau nhức xương khớp, tê bì chân tay (Đuôi bò, Móng giò, Lá lốt, Gừng...).
6. **`nhuan_phe_tri_ho`:** Nhuận phế chỉ khái, trị ho khan, rát họng, bổ phổi (Lê hấp đường phèn, Bách hợp, Mộc nhĩ trắng...).
7. **`ha_ap_tim_mach`:** Hạ mỡ máu, ổn định huyết áp, bảo vệ thành mạch (Mộc nhĩ đen, Cần tây, Nấm hương...).
8. **`ich_than_bo_tinh`:** Bổ thận tráng dương, cường kiện gân cốt (Kỷ tử, Đậu đen, Hạt óc chó...).
9. **`duong_nhan_chong_lao_hoa`:** Chống oxy hóa, dưỡng da hồng hào tươi trẻ (Yến sào, Tuyết yến, Hạt sen, Táo đỏ...).
10. **`giai_ruou_giai_doc_gan`:** Thanh nhiệt giải rượu, bảo vệ tế bào gan (Sắn dây, Nước mía gừng...).
11. **`giam_beo_thanh_loc`:** Tiêu mỡ thừa, thanh lọc độc tố cơ thể (Lá sen, Gạo lứt, Cần tây...).
12. **`loi_tieu_tieu_phu`:** Lợi niệu thông lâm, giảm phù thũng (Râu ngô, Ý dĩ, Đậu đỏ...).

---

## 5. THỰC THI & KIỂM ĐỊNH KHOA HỌC (EXPERIMENTAL VERIFICATION)

Hệ thống đã trải qua quy trình thẩm định thuật toán và kiểm soát an toàn dữ liệu với **5 tiêu chí chuẩn**:

1. **Thẩm định nạp Database toàn vẹn:** Xác nhận nạp đủ 3,570 loài từ `nutraceutical_registry.json` không xảy ra lỗi schema hoặc thiếu trường dữ liệu.
2. **Thẩm định loài an toàn (Sâm bố chính - *Abelmoschus sagittifolius*, GBIF #3940600):**
   - Xác nhận `isSafe = True`.
   - Sinh tự động 2 công thức chuẩn: *Trà thảo mộc dưỡng sinh* & *Canh tiềm bồi bổ khí huyết*.
3. **Test loài kịch độc (Lá ngón - *Gelsemium elegans*, GBIF #4020282):**
   - Xác nhận `isSafe = False`.
   - Cảnh báo: `DANGER_CRITICAL` — `"CÂY CÓ ĐỘC — CẤM ĂN UỐNG"`.
   - Số công thức sinh ra: **0 công thức** (chặn gợi ý chế biến).
4. **Test truy vấn theo triệu chứng ("mất ngủ", "nóng trong"):**
   - Trả về danh sách ứng viên có điểm tương quan cao nhất (*Muồng đen, Muồng trâu, Tâm sen...*).
5. **Test kiểm soát cấm kỵ (Contraindication Constraint Test):**
   - Thảo dược nhóm Sâm tự động gắn cờ cảnh báo: *Không dùng cùng Củ cải trắng và Trà đặc*.

**Kết quả kiểm thử:** Các ca kiểm thử an toàn và tương thích nêu trên đều trả về kết quả đúng như thiết kế.

---

## 6. HƯỚNG DẪN TÍCH HỢP REST API

Hệ thống cung cấp 4 endpoint REST API chuẩn hóa tại `backend/routes.py`:

### 1. Gợi ý theo loài vừa nhận diện
```http
POST /api/nutraceutical/recommend
Content-Type: application/json

{
  "speciesKey": "3940600",
  "healthGoal": "bo_khi_duong_huyet",
  "userConstitution": null
}
```

### 2. Tìm kiếm theo triệu chứng / thể trạng người dùng
```http
POST /api/nutraceutical/search
Content-Type: application/json

{
  "query": "mất ngủ khó ngủ stress",
  "userConstitution": "cold_constitution",
  "gradeFilter": "CULINARY_TONIC",
  "topK": 8
}
```

### 3. Lấy siêu dữ liệu thể trạng cho UI
```http
GET /api/nutraceutical/metadata
```

### 4. Lấy chi tiết hồ sơ ẩm thực của một loài
```http
GET /api/nutraceutical/profile/{species_key}
```

---

## 7. ĐÓNG GÓP CHO BÀI BÁO KHOA HỌC (SCIENTIFIC NOVELTY)

Trong báo cáo tổng hợp của đề tài, module này đóng vai trò là **phần mở rộng ứng dụng thực tiễn (Safe-Constrained Nutraceutical Recommendation System)**:
- Mở rộng bài toán phân loại ảnh thực vật/nấm sang tra cứu thông tin và cảnh báo an toàn sử dụng.
- Kết hợp bộ lọc chất lượng ảnh (IQA) + Bộ lọc OOD ở tầng thị giác với Bộ lọc Độc tính (Toxicity Gate) ở tầng tra cứu, giảm rủi ro hiển thị gợi ý sai cho loài có độc.

---
*Nhóm nghiên cứu dự án BioLens Vietnam — Trường Đại học Văn Lang.*
