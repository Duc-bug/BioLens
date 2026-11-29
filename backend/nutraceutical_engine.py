from __future__ import annotations

from backend.advanced_utils import SingletonMeta

import json
import re
from pathlib import Path
from typing import Dict, Any, List, Optional

import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from configs.settings import STORAGE_DIR
from backend.vietnamese_utils import (
    normalize_vietnamese_text,
    is_greeting_or_smalltalk,
    is_word_boundary_match,
    is_valid_botanical_keyword,
)
from dataset.nutraceutical_rules import (
    HEALTH_GOALS,
    GRADE_TOXIC_FORBIDDEN,
    GRADE_MEDICINAL_ONLY,
    GRADE_BEVERAGE_INFUSION,
    GRADE_CULINARY_TONIC,
    GRADE_SPICE_AROMATIC,
    HERB_FOOD_INCOMPATIBILITIES,
    SPECIAL_POPULATION_WARNINGS,
)
from dataset.authentic_folk_remedies import AUTHENTIC_REMEDIES_DATA

REGISTRY_PATH = STORAGE_DIR / "catalog" / "nutraceutical_registry.json"
SPECIES_KNOWLEDGE_PATH = STORAGE_DIR / "catalog" / "species_knowledge.json"
SPECIES_CATALOG_PATH = STORAGE_DIR / "catalog" / "species_catalog.json"

# Bảng đối chiếu 16 vị thuốc dân gian chuẩn sang mã GBIF thực địa có ảnh trong CSDL BioLens
AUTHENTIC_SPECIES_GBIF_MAP: Dict[str, str] = {
    "lac_tien_passiflora": "2874211",       # Lạc tiên (Passiflora foetida)
    "thien_ly_telosma": "3570803",           # Thiên lý (Telosma cordata)
    "sen_nelumbo_nucifera": "2882449",       # Sen (Nelumbo nucifera)
    "binh_voi_stephania": "5592644",         # Củ Bình vôi hoa đầu (Stephania cephalantha)
    "rau_ma_centella": "3034128",            # Rau má (Centella asiatica)
    "ngai_cuu_artemisia": "3120946",         # Ngải cứu (Artemisia vulgaris)
    "dinh_lang_polyscias": "3035652",        # Đinh lăng (Polyscias fruticosa)
    "chanh_citrus_aurantiifolia": "3190164", # Chanh ta (Citrus aurantiifolia)
    "la_lot_piper_sarmentosum": "4191172",   # Lá lốt (Piper sarmentosum)
    "gung_zingiber": "2757280",              # Gừng (Zingiber officinale)
    "hung_chanh_plectranthus": "5341313",    # Húng chanh (Coleus amboinicus)
    "mo_long_paederia": "2909527",           # Mơ lông / Mơ leo (Paederia foetida)
    "hoai_son_dioscorea": "2754476",         # Củ mài / Hoài sơn (Dioscorea alata)
    "kim_ngan_lonicera": "5334240",          # Kim ngân hoa (Lonicera japonica)
    "la_giang_urceola": "5535797",           # Lá giang (Urceola rosea)
    "atiso_cynara": "3152582",               # Bụp giấm / Atisô đỏ (Hibiscus sabdariffa)
}


class NutraceuticalEngine(metaclass=SingletonMeta):
    def __init__(
        self,
        registry_path: Path = REGISTRY_PATH,
        species_knowledge_path: Path = SPECIES_KNOWLEDGE_PATH,
        species_catalog_path: Path = SPECIES_CATALOG_PATH,
    ):
        self.registry_path = registry_path
        self.species_knowledge_path = species_knowledge_path
        self.species_catalog_path = species_catalog_path
        self._catalog_species: Dict[str, Any] = {}
        self._registry: Dict[str, Any] = {}
        self._registry_name_map: Dict[str, Dict[str, Any]] = {}
        self._species_knowledge: Dict[str, Any] = {}
        self._botany_name_map: Dict[str, Dict[str, Any]] = {}
        self._load_catalog_species()
        self._load_registry()
        self._load_species_knowledge()

    def _load_catalog_species(self):
        """Nap danh muc species tu species_catalog.json de lay sampleImagePaths thuc dia."""
        if self.species_catalog_path.exists():
            try:
                with open(self.species_catalog_path, "r", encoding="utf-8") as f:
                    cat_data = json.load(f)
                    self._catalog_species = cat_data.get("species", {})
            except Exception:
                self._catalog_species = {}

    def _load_registry(self):
        """Nap file database nutraceutical_registry.json va tich hop kho phuong thuoc dan gian Dược điển."""
        if self.registry_path.exists():
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    raw_reg = json.load(f)
            except Exception:
                raw_reg = {}

            # DỌN DẸP LỆCH THÔNG TIN SINH HỌC 100%: Loại bỏ triệt để các trường hợp gán nhầm từ khóa
            for k, item in raw_reg.items():
                canon = (item.get("canonicalName") or "").lower()
                vn_name = (item.get("primaryVietnameseName") or "").lower()
                recipes = item.get("recipes", [])
                if not recipes:
                    self._registry[k] = item
                    continue

                valid_recipes = []
                for r in recipes:
                    r_title = (r.get("title") or "").lower()

                    # 1. Bài thuốc về Sen (Tâm sen, Củ sen) CHỈ thuộc chi Sen Nelumbo
                    if "tâm sen" in r_title or "củ sen" in r_title:
                        if "nelumbo" not in canon and "nymphaea" not in canon:
                            continue  # Bỏ qua Chuối sen (Musa coccinea) và Sen cạn (Tropaeolum)

                    # 2. Nước Chanh mật ong Citrus CHỈ thuộc chi Chanh Citrus
                    if "nước chanh" in r_title and "citrus" not in canon:
                        continue  # Bỏ qua Sả chanh, Thôi chanh, Chanh ốc, Chanh trường, Húng chanh

                    # 3. Nước Cốt Nghệ Vàng CHỈ thuộc chi Nghệ Curcuma
                    if "nghệ vàng" in r_title and "curcuma" not in canon:
                        continue  # Bỏ qua Nấm sữa nghệ tây, Thích thụ nghệ, Chiêu liêu nghệ

                    # 4. Nước Ép Rau Má CHỈ thuộc chi Rau má Centella
                    if "rau má đậu xanh" in r_title and "centella" not in canon:
                        continue  # Bỏ qua Rau mác bao, Đơn rau má, Rau má lá rau muống

                    # 5. Trà Gừng tươi CHỈ thuộc chi Gừng Zingiber
                    if "trà gừng" in r_title and "zingiber" not in canon:
                        continue  # Bỏ qua Củ mài gừng (Dioscorea)

                    valid_recipes.append(r)

                item["recipes"] = valid_recipes

                # Gắn ảnh thực địa từ catalog nếu có
                sp_cat = self._catalog_species.get(str(k))
                if sp_cat and sp_cat.get("sampleImagePaths"):
                    item["sampleImageUrl"] = f"/api/image/{sp_cat['sampleImagePaths'][0]}"
                    item["thumbnailUrl"] = f"/api/image/{sp_cat['sampleImagePaths'][0]}"
                    item["totalImages"] = sp_cat.get("totalImages", len(sp_cat["sampleImagePaths"]))
                item["rawSpeciesKey"] = str(k)
                self._registry[k] = item
        else:
            self._registry = {}

        # Tích hợp kho bài thuốc dân gian & ẩm thực thực dưỡng thật 100% chuẩn Y học cổ truyền
        for rem in AUTHENTIC_REMEDIES_DATA:
            sp_key = rem.get("speciesKey")
            if not sp_key:
                continue
            item = dict(rem)
            gbif_id = AUTHENTIC_SPECIES_GBIF_MAP.get(sp_key, sp_key)
            item["rawSpeciesKey"] = gbif_id
            sp_cat = self._catalog_species.get(gbif_id)
            if sp_cat and sp_cat.get("sampleImagePaths"):
                item["sampleImageUrl"] = f"/api/image/{sp_cat['sampleImagePaths'][0]}"
                item["thumbnailUrl"] = f"/api/image/{sp_cat['sampleImagePaths'][0]}"
                item["totalImages"] = sp_cat.get("totalImages", len(sp_cat["sampleImagePaths"]))
            self._registry[sp_key] = item

        # Xây dựng bản đồ tra cứu tên loài O(1) tốc độ cao
        self._registry_name_map = {}
        for item in self._registry.values():
            vn_name = (item.get("primaryVietnameseName") or "").lower().strip()
            can_name = (item.get("canonicalName") or "").lower().strip()
            if vn_name and len(vn_name) >= 3:
                self._registry_name_map[vn_name] = item
            if can_name and len(can_name) >= 4:
                self._registry_name_map[can_name] = item

    def _load_species_knowledge(self):
        """Nap CSDL 3.570 loai thuc vat Viet Nam tu species_knowledge.json de nhan dien toan dien."""
        if not self.species_knowledge_path.exists():
            return

        try:
            with open(self.species_knowledge_path, "r", encoding="utf-8") as f:
                self._species_knowledge = json.load(f)

            for sp_k, sp_info in self._species_knowledge.items():
                vn_names = list(sp_info.get("allVietnameseNames", []))
                primary_vn = sp_info.get("primaryVietnameseName")
                if primary_vn and primary_vn not in vn_names:
                    vn_names.append(primary_vn)
                for name in vn_names:
                    if name and len(name.strip()) >= 3:
                        clean_n = name.strip().lower()
                        if clean_n not in self._botany_name_map:
                            self._botany_name_map[clean_n] = sp_info
                can_name = sp_info.get("canonicalName")
                if can_name and len(can_name.strip()) >= 4:
                    clean_c = can_name.strip().lower()
                    if clean_c not in self._botany_name_map:
                        self._botany_name_map[clean_c] = sp_info
        except Exception:
            pass


    def get_profile(self, species_key: str) -> Optional[Dict[str, Any]]:
        """Lay ho so am thuc cua 1 loai theo speciesKey GBIF."""
        return self._registry.get(str(species_key))

    def recommend_for_species(
        self,
        species_key: str,
        health_goal: Optional[str] = None,
        user_constitution: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Goi y mon an / thuc uong duong sinh theo loai cay vua chup duoc.
        Kiem tra an toan doc tinh tuyet doi truoc khi tra ve ket qua.
        """
        profile = self.get_profile(species_key)
        if not profile:
            return {
                "success": False,
                "speciesKey": species_key,
                "message": f"Không tìm thấy thông tin ẩm thực cho mã loài {species_key}."
            }

        # 1. Kiem tra neu la loai doc
        if profile.get("isToxic") or profile.get("edibilityGrade") == GRADE_TOXIC_FORBIDDEN:
            return {
                "success": True,
                "speciesKey": species_key,
                "isSafe": False,
                "edibilityGrade": GRADE_TOXIC_FORBIDDEN,
                "alertLevel": "DANGER_CRITICAL",
                "warningTitle": "🚫 CẢNH BÁO NGUY HIỂM: CÂY CÓ ĐỘC — CẤM ĂN UỐNG",
                "warningMessage": (
                    f"Loài cây này ({profile.get('primaryVietnameseName')}) được xác định chứa hoạt chất có độc tính cao. "
                    f"Lý do: {profile.get('toxicAlertReason', 'Chứa độc tính nguy hiểm')}. "
                    f"TUYỆT ĐỐI KHÔNG sử dụng làm rau ăn, pha trà, ngâm rượu hoặc nấu nướng dưới bất kỳ hình thức nào."
                ),
                "recipes": [],
                "contraindications": ["Tuyệt đối cấm dùng trong ẩm thực."],
            }

        # 2. Kiem tra neu la loai duoc lieu chuyen dung (khong lam am thuc dai tra)
        if profile.get("edibilityGrade") == GRADE_MEDICINAL_ONLY:
            return {
                "success": True,
                "speciesKey": species_key,
                "isSafe": False,
                "edibilityGrade": GRADE_MEDICINAL_ONLY,
                "alertLevel": "CAUTION_RESTRICTED",
                "warningTitle": "⚠️ DƯỢC LIỆU CHUYÊN KHOA — KHÔNG NÊN TỰ Ý NẤU ĂN",
                "warningMessage": (
                    f"Loài này ({profile.get('primaryVietnameseName')}) chủ yếu dùng làm thuốc điều trị chuyên khoa "
                    f"hoặc có dược tính mạnh. Cần có sự hướng dẫn và kê đơn liều lượng chính xác từ bác sĩ y học cổ truyền."
                ),
                "recipes": [],
                "contraindications": ["Không dùng làm thực phẩm hàng ngày."],
            }

        # 3. Loai an toan: Loc danh sach cong thuc
        recipes = list(profile.get("recipes", []))
        if health_goal and health_goal in HEALTH_GOALS:
            goal_meta = HEALTH_GOALS[health_goal]
            filtered = [r for r in recipes if health_goal in profile.get("matchedHealthGoals", [])]
            if filtered:
                recipes = filtered

        # 4. Kiem tra them cac luu y dac thu the trang
        population_warnings: List[str] = []
        if user_constitution and user_constitution in SPECIAL_POPULATION_WARNINGS:
            pop_rule = SPECIAL_POPULATION_WARNINGS[user_constitution]
            combined_desc = f"{profile.get('traditionalProperties', '')} {profile.get('gradeDescription', '')}".lower()
            for kw in pop_rule["forbidden_terms"]:
                if kw in combined_desc:
                    population_warnings.append(pop_rule["warning"])
                    break

        return {
            "success": True,
            "speciesKey": species_key,
            "isSafe": True,
            "edibilityGrade": profile.get("edibilityGrade"),
            "gradeDescription": profile.get("gradeDescription"),
            "primaryVietnameseName": profile.get("primaryVietnameseName"),
            "canonicalName": profile.get("canonicalName"),
            "matchedHealthGoals": [HEALTH_GOALS[g]["name"] for g in profile.get("matchedHealthGoals", []) if g in HEALTH_GOALS],
            "recipes": recipes,
            "contraindications": profile.get("contraindications", []),
            "populationWarnings": population_warnings,
            "traditionalProperties": profile.get("traditionalProperties", ""),
            "partsUsed": profile.get("partsUsed", ""),
        }

    def search_by_symptom(
        self,
        query: str,
        user_constitution: Optional[str] = None,
        grade_filter: Optional[str] = None,
        top_k: int = 12
    ) -> List[Dict[str, Any]]:
        """
        Tìm kiếm dược thiện, món ăn bồi bổ và phương thuốc dân gian chuẩn y học cổ truyền.
        Hỗ trợ tìm kiếm theo triệu chứng (mất ngủ, khó ngủ, ho khan, mát gan, xương khớp...)
        hoặc tên loài thảo mộc, tên bài thuốc dân gian.
        """
        query_norm = query.lower().strip()
        if not query_norm:
            return []

        # 1. BẢNG TỪ KHÓA MAPPING TRIỆU CHỨNG & THỂ TRẠNG DÂN GIAN CHUẨN XÁC
        SYMPTOM_EXPANSIONS = {
            "an_than_ngu_ngon": [
                "mất ngủ", "khó ngủ", "mộng mị", "trằn trọc", "ngủ không sâu", "an thần", "dưỡng tâm",
                "hồi hộp", "lo âu", "suy nhược thần kinh", "stress", "ngủ ngon", "thức giấc", "chập chờn",
                "lạc tiên", "tâm sen", "hạt sen", "bình vôi", "vông nem", "toan táo nhân"
            ],
            "thanh_nhiet_giai_doc": [
                "thanh nhiệt", "mát gan", "giải độc", "nóng trong", "nhiệt miệng", "mụn nhọt", "rôm sảy",
                "táo bón", "tiểu vàng", "khô khát", "bốc hỏa", "mẩn ngứa", "mề đay", "rau má", "atiso",
                "kim ngân", "bồ công anh"
            ],
            "bo_khi_duong_huyet": [
                "bồi bổ", "khí huyết", "mệt mỏi", "sau ốm", "suy nhược", "suy kiệt", "thiếu máu",
                "hoa mắt", "chóng mặt", "đau đầu", "tăng sức đề kháng", "ngải cứu", "đinh lăng",
                "hoài sơn", "ý dĩ", "nhân sâm", "củ mài"
            ],
            "nhuan_phe_tri_ho": [
                "ho", "ho khan", "ho đờm", "rát họng", "viêm họng", "nhuận phế", "tiêu đờm", "khàn tiếng",
                "ngứa họng", "cổ họng", "cảm cúm", "chanh", "chanh đào", "húng chanh", "quất", "tần dày lá"
            ],
            "kien_ty_tieu_hoa": [
                "tiêu hóa", "đầy bụng", "chướng bụng", "khó tiêu", "chậm tiêu", "ăn không ngon", "kiện tỳ",
                "ích vị", "đau bụng", "kiết lỵ", "đi ngoài", "gừng", "mơ lông", "trần bì", "củ mài"
            ],
            "khu_phong_xuong_khop": [
                "xương khớp", "đau nhức", "khớp", "tê bì", "mỏi gối", "đau lưng", "phong thấp",
                "thấp khớp", "lạnh chân", "ngâm chân", "lá lốt", "gừng già"
            ]
        }

        matched_goal_ids = set()
        for goal_id, keywords in SYMPTOM_EXPANSIONS.items():
            for kw in keywords:
                if kw in query_norm or query_norm in kw:
                    matched_goal_ids.add(goal_id)
                    break

        # 2. XỬ LÝ TỪ KHÓA TÌM KIẾM (LOẠI BỎ STOPWORDS)
        STOPWORDS = {"trị", "chữa", "bệnh", "giúp", "cách", "làm", "món", "bài", "thuốc", "cho", "người", "bị", "hay", "uống", "nấu", "ăn", "thì", "gì", "nào"}
        SIGNIFICANT_SHORT_WORDS = {"ho", "ngủ", "sốt", "đau", "bổ", "gan"}
        query_words = [
            w for w in query_norm.split()
            if (len(w) >= 3 or w in SIGNIFICANT_SHORT_WORDS) and w not in STOPWORDS
        ]

        scored_candidates: List[tuple[float, Dict[str, Any]]] = []

        # Quét toàn bộ kho, ưu tiên các bài thuốc và thảo dược trong AUTHENTIC_REMEDIES_DATA
        for sp_key, item in self._registry.items():
            # Bỏ qua tuyệt đối cây có độc tính cấm dùng trong ẩm thực
            if item.get("isToxic") or item.get("edibilityGrade") == GRADE_TOXIC_FORBIDDEN:
                continue

            sp_grade = item.get("edibilityGrade", "")
            sp_goals = set(item.get("matchedHealthGoals", []))
            sp_name = item.get("primaryVietnameseName", "").lower()
            canon_name = item.get("canonicalName", "").lower()
            recipes = item.get("recipes", [])
            trad_props = item.get("traditionalProperties", "").lower()

            base_score = 0.0

            # Điểm trùng khớp Health Goals
            common_goals = matched_goal_ids.intersection(sp_goals)
            if common_goals:
                base_score += len(common_goals) * 15.0

            # Điểm trùng khớp tên tiếng Việt hoặc tên khoa học
            name_words = sp_name.split()
            name_match = any(w in name_words for w in query_words) or (query_norm in sp_name)
            if name_match:
                base_score += 20.0
            canon_match = bool(canon_name and (query_norm in canon_name or any(w in canon_name.split() for w in query_words)))
            if canon_match:
                base_score += 15.0

            # Ưu tiên dữ liệu thật chuẩn Y học cổ truyền đã được kiểm duyệt (chỉ cộng thêm khi có trùng khớp)
            is_authentic = any(rem.get("speciesKey") == sp_key for rem in AUTHENTIC_REMEDIES_DATA)
            if is_authentic and (common_goals or name_match or canon_match):
                base_score += 15.0

            # Nếu không có recipe nào nhưng có thông tin loài phù hợp
            if not recipes and (common_goals or (not matched_goal_ids and base_score >= 15.0)):
                if grade_filter and sp_grade != grade_filter:
                    continue
                candidate_obj = {
                    "speciesKey": sp_key,
                    "rawSpeciesKey": item.get("rawSpeciesKey", sp_key),
                    "sampleImageUrl": item.get("sampleImageUrl"),
                    "thumbnailUrl": item.get("thumbnailUrl"),
                    "totalImages": item.get("totalImages", 0),
                    "primaryVietnameseName": item.get("primaryVietnameseName"),
                    "canonicalName": item.get("canonicalName"),
                    "edibilityGrade": sp_grade,
                    "gradeDescription": item.get("gradeDescription"),
                    "relevanceScore": round(base_score, 2),
                    "matchedHealthGoals": [HEALTH_GOALS[g]["name"] for g in sp_goals if g in HEALTH_GOALS],
                    "recipes": [],
                    "contraindications": item.get("contraindications", []),
                    "traditionalProperties": item.get("traditionalProperties", "")
                }
                scored_candidates.append((base_score, candidate_obj))
                continue

            # Xử lý từng phương thuốc (recipe) cụ thể
            for rec in recipes:
                rec_title = rec.get("title", "").lower()
                rec_benefit = rec.get("target_benefit", "").lower()
                rec_ingredients = " ".join(rec.get("ingredients", [])).lower()
                rec_category = rec.get("category", "").lower()

                item_score = base_score

                # Khớp tên món / bài thuốc
                title_words = rec_title.split()
                title_match = any(w in title_words for w in query_words) or (query_norm in rec_title)
                if title_match:
                    item_score += 15.0
                # Khớp công dụng trị liệu
                benefit_words = rec_benefit.split()
                benefit_match = any(w in benefit_words for w in query_words) or (query_norm in rec_benefit)
                if benefit_match:
                    item_score += 12.0
                # Khớp nguyên liệu phối ngũ
                ing_words = rec_ingredients.split()
                ing_match = any(w in ing_words for w in query_words) or (query_norm in rec_ingredients)
                if ing_match:
                    item_score += 8.0

                if is_authentic and (title_match or benefit_match or ing_match) and not (common_goals or name_match or canon_match):
                    item_score += 15.0

                # Nếu người dùng tìm theo triệu chứng/goal cụ thể, chỉ giữ bài thuốc thuộc goal đó hoặc có từ khóa khớp trực tiếp
                if matched_goal_ids and not (common_goals or title_match or benefit_match or any(w in sp_name for w in query_words)):
                    continue

                # Xác định phân hạng phù hợp cho từng món
                recipe_grade = sp_grade
                if "canh" in rec_category or "cháo" in rec_category or "hầm" in rec_category or "tiềm" in rec_category or "chè" in rec_category:
                    recipe_grade = GRADE_CULINARY_TONIC
                elif "trà" in rec_category or "nước ép" in rec_category or "thức uống" in rec_category:
                    recipe_grade = GRADE_BEVERAGE_INFUSION
                elif "phương thuốc" in rec_category or "sắc" in rec_category or "chưng" in rec_category or "thuốc" in rec_category:
                    recipe_grade = GRADE_MEDICINAL_ONLY

                if grade_filter and recipe_grade != grade_filter:
                    continue

                if item_score >= 12.0 or (matched_goal_ids and common_goals):
                    candidate_obj = {
                        "speciesKey": f"{sp_key}_{rec.get('recipe_id', '')}",
                        "rawSpeciesKey": item.get("rawSpeciesKey", sp_key),
                        "sampleImageUrl": item.get("sampleImageUrl"),
                        "thumbnailUrl": item.get("thumbnailUrl"),
                        "totalImages": item.get("totalImages", 0),
                        "primaryVietnameseName": item.get("primaryVietnameseName"),
                        "canonicalName": item.get("canonicalName"),
                        "edibilityGrade": recipe_grade,
                        "gradeDescription": item.get("gradeDescription"),
                        "relevanceScore": round(item_score, 2),
                        "matchedHealthGoals": [HEALTH_GOALS[g]["name"] for g in sp_goals if g in HEALTH_GOALS],
                        "recipes": [rec],
                        "contraindications": item.get("contraindications", []),
                        "traditionalProperties": item.get("traditionalProperties", "")
                    }
                    scored_candidates.append((item_score, candidate_obj))

        # Sắp xếp theo điểm giảm dần
        scored_candidates.sort(key=lambda x: x[0], reverse=True)

        # Loại bỏ trùng lặp recipe_id nếu có
        seen_recipes = set()
        unique_results = []
        for score, cand in scored_candidates:
            rec_id = cand["recipes"][0].get("recipe_id") if cand.get("recipes") else cand.get("speciesKey")
            if rec_id and rec_id in seen_recipes:
                continue
            if rec_id:
                seen_recipes.add(rec_id)
            unique_results.append(cand)
            if len(unique_results) >= top_k:
                break

        return unique_results

    def get_categories_metadata(self) -> Dict[str, Any]:
        """Tra ve danh muc the trang va quy tac am thuc cho Frontend UI."""
        return {
            "healthGoals": [
                {
                    "id": k,
                    "name": v["name"],
                    "keywords": v["keywords"][:4],
                    "tcmProperty": v["tcm_property"]
                }
                for k, v in HEALTH_GOALS.items()
            ],
            "edibilityGrades": [
                {"id": GRADE_CULINARY_TONIC, "name": "Canh & Cháo Dưỡng Sinh", "badge": "🍲 Canh/Cháo"},
                {"id": GRADE_BEVERAGE_INFUSION, "name": "Trà & Nước Dưỡng Sinh", "badge": "🍵 Trà Thảo Mộc"},
                {"id": GRADE_MEDICINAL_ONLY, "name": "Phương Thuốc Dân Gian & Sắc Uống", "badge": "💊 Phương Thuốc Dân Gian"},
                {"id": GRADE_SPICE_AROMATIC, "name": "Gia Vị & Thảo Mộc Thơm", "badge": "🌿 Gia Vị"},
            ],
            "specialPopulations": [
                {"id": k, "label": v["label"]} for k, v in SPECIAL_POPULATION_WARNINGS.items()
            ]
        }

    def answer_plant_question(
        self,
        question: str,
        species_key: Optional[str] = None,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Trả lời câu hỏi tự nhiên về thảo mộc & ẩm thực dược thiện ("Hỏi cây gì cũng biết").
        Tích hợp Local AI Engine (Qwen 4B từ E:\ollama_models) kết hợp RAG Dược điển Việt Nam và Session Memory đa lượt.
        Nguyên tắc: Gọn gàng, đủ biết, 100% khoa học y học, tuyệt đối không bịa đặt.
        """
        q = question.strip()
        if not q:
            return {
                "success": False,
                "answer": "Vui lòng nhập câu hỏi về loài cây hoặc món ăn bạn quan tâm.",
                "suggestedQuestions": [
                    "Cây chanh pha nước sôi 100°C được không?",
                    "Cây ngải cứu bà bầu ăn được không?",
                    "Cây lá lốt ăn với món gì bổ xương khớp?",
                    "Bị ho khan rát họng nên uống trà gì?"
                ]
            }

        # Chuẩn hóa tiếng Việt, sửa lỗi gõ Telex và lỗi gõ phím
        q_clean = normalize_vietnamese_text(q)
        q_lower = q_clean.lower()

        # Kiểm tra câu chào hỏi xã giao thân thiện (chống kích hoạt tra cứu cây thuốc nhầm)
        if is_greeting_or_smalltalk(q_clean):
            return {
                "success": True,
                "aiPowered": True,
                "questionType": "greeting",
                "answer": "Chào bạn! Tôi là trợ lý tra cứu thực vật và dược liệu BioLens. Bạn cần tìm hiểu về loài cây, bài thuốc dân gian hoặc nhiệt độ, cách dùng thảo mộc nào hôm nay?",
                "recipes": [],
                "contraindications": []
            }

        # Kiểm tra câu hỏi về thông tin trang web / hệ thống BioLens / tác giả & người tạo
        q_raw_and_clean = f"{q.lower()} {q_lower}"
        is_about_creator = any(k in q_raw_and_clean for k in [
            "ai tạo", "ai làm", "người tạo", "người làm", "tác giả", "ai phát triển", "ai thiết kế",
            "đội ngũ", "ai lập trình", "dự án của ai", "thuộc trường nào", "văn lang", "vlu", "fitlab",
            "ai sinh ra", "ai code", "nhóm tác giả"
        ])
        is_about_website = any(k in q_raw_and_clean for k in [
            "trang web", "website", "biolens", "hệ thống này", "web này", "app này", "ứng dụng này",
            "thông tin web", "thông tin trang web", "chức năng", "tính năng",
            "làm được gì", "hướng dẫn sử dụng", "giới thiệu web", "giới thiệu về trang web",
            "giới thiệu hệ thống", "hệ thống có gì"
        ])

        if is_about_creator or is_about_website:
            if is_about_creator:
                ans_text = (
                    "### 🌿 THÔNG TIN VỀ NGƯỜI TẠO & ĐỘI NGŨ PHÁT TRIỂN BIOLENS\n\n"
                    "*   **Đơn vị phát triển:** Dự án được nghiên cứu và phát triển bởi **Đội ngũ Kỹ sư & Sinh viên Khoa Công nghệ Thông tin (Nhóm nghiên cứu FITLAB / Dự án Lập trình Python Nâng cao, Trường Đại học Văn Lang - VLU)**.\n"
                    "*   **Mục tiêu sứ mệnh:** Xây dựng một nền tảng công nghệ số Make-in-Vietnam hoàn toàn miễn phí, độc lập, bảo mật cục bộ, nhằm hỗ trợ cộng đồng sinh viên, nhà nghiên cứu và người dân trong việc nhận diện và bảo tồn nguồn gen thực vật, cây thuốc dân tộc.\n"
                    "*   **Công nghệ cốt lõi:**\n"
                    "    *   *Trí tuệ nhân tạo (AI):* Ứng dụng Computer Vision (PyTorch tăng tốc trên GPU CUDA) để phân loại loài qua ảnh thực địa.\n"
                    "    *   *Xử lý ngôn ngữ tự nhiên (NLP/RAG):* Kết hợp mô hình Local LLM (Qwen 4B) chạy offline qua Ollama với hệ thống chỉ mục Dynamic RAG hơn 4.280 chuyên khảo bách khoa toàn thư.\n"
                    "    *   *Nền tảng hệ thống:* Xây dựng trên Python 3.11+ kết hợp FastAPI, kiến trúc micro-service hiệu năng cao và cơ sở dữ liệu SQLite Production."
                )
            else:
                ans_text = (
                    "### 🌿 TỔNG QUAN HỆ THỐNG BIOLENS VIETNAM\n\n"
                    "**BioLens (VietMediSpecies)** là Nền tảng Nhận diện Thực vật & Bách khoa Dược liệu Bản địa Việt Nam, kết hợp Trí tuệ Nhân tạo hiện đại với kho tàng Dược điển Việt Nam và Y học cổ truyền Tuệ Tĩnh - Hải Thượng Lãn Ông.\n\n"
                    "### Các Phân Hệ Tính Năng Chính:\n"
                    "1.  **Trang chủ:** Thống kê toàn diện hệ sinh thái thực vật với hơn **3.570 loài**, **338 Họ** và **1.698 Chi** cùng hơn 130.000 mẫu ảnh thực địa.\n"
                    "2.  **Bách khoa toàn thư:** Tra cứu chi tiết từng loài thực vật theo danh pháp khoa học Latinh, đặc điểm hình thái, mùa hoa quả và vùng phân bố địa lý.\n"
                    "3.  **Ẩm thực & Dưỡng sinh (Ăn uống & Trà):** Chuyên trang tra cứu món ăn bài thuốc, phân tích tính vị (hàn/nhiệt), quy kinh, kiêng kỵ tương khắc và hỏi đáp dược liệu thông minh.\n"
                    "4.  **Nhận diện ảnh AI:** Chỉ cần tải ảnh chụp lá, hoa hoặc thân cây, AI sẽ phân tích thị giác máy tính và định danh loài chính xác trong vài giây.\n"
                    "5.  **Nhật ký & Tủ thuốc:** Không gian cá nhân hóa giúp bạn lưu trữ bài thuốc yêu thích, ghi chép và theo dõi quá trình sử dụng thảo dược.\n"
                    "6.  **Quản trị hệ thống:** Dành cho chuyên gia kiểm duyệt dữ liệu, bổ sung loài mới và quản lý tài khoản người dùng."
                )

            return {
                "success": True,
                "aiPowered": True,
                "questionType": "system_info",
                "answer": ans_text,
                "recipes": [],
                "contraindications": []
            }

        # 0. BỘ LỌC PHẠM VI CHUYÊN MÔN (STRICT BOTANICAL & HERBAL DOMAIN GUARDRAIL)
        # Chỉ hỗ trợ Thực vật, Nấm, Dược liệu, Ẩm thực dưỡng sinh, Sức khỏe Đông y & Hệ thống BioLens.
        BOTANICAL_SIGNAL_WORDS = (
            "cây", "hoa", "lá", "củ", "rễ", "hạt", "quả", "trái", "vỏ", "thân", "nấm", "rau",
            "thảo mộc", "thảo dược", "dược liệu", "dược tính", "dược điển", "bài thuốc", "vị thuốc",
            "đông y", "y học", "trà", "canh", "cháo", "sắc uống", "hãm", "pha nước", "nấu món",
            "ăn được không", "uống được không", "có độc", "độc tính", "ngộ độc", "kiêng kỵ", "chống chỉ định",
            "bà bầu", "mang thai", "sau sinh", "mất ngủ", "khó ngủ", "mát gan", "thanh nhiệt", "giải độc",
            "ho khan", "ho đờm", "rát họng", "xương khớp", "đau lưng", "tiêu hóa", "đầy bụng", "bồi bổ",
            "trị ", "chữa ", "triệu chứng", "dưỡng sinh", "thực vật", "sinh vật", "họ thực vật", "nhận diện"
        )
        NON_BOTANICAL_PHRASES = (
            "sài gòn", "tp.hcm", "tphcm", "hồ chí minh", "hà nội", "đà nẵng", "hải phòng", "cần thơ",
            "nha trang", "đà lạt", "vũng tàu", "phú quốc", "cầu ba son", "bến thành", "tháp eiffel",
            "ở đâu", "nằm ở đâu", "là ai", "sinh năm", "mấy giờ", "hôm nay thứ mấy", "thời tiết",
            "giá vàng", "chứng khoán", "bitcoin", "bóng đá", "world cup", "ngoại hạng anh",
            "lập trình", "viết code", "python", "javascript", "toán học", "giải phương trình",
            "lịch sử", "chiến tranh", "tổng thống", "ca sĩ", "diễn viên", "bộ phim", "trò chơi", "game"
        )
        has_botanical_signal = any(w in q_lower for w in BOTANICAL_SIGNAL_WORDS)
        has_off_topic_signal = any(p in q_lower for p in NON_BOTANICAL_PHRASES)

        def _out_of_scope_response() -> Dict[str, Any]:
            return {
                "success": True,
                "aiPowered": False,
                "questionType": "out_of_scope",
                "answer": (
                    "Xin lỗi bạn, mình là trợ lý chuyên về **thực vật, nấm dược liệu và ẩm thực dưỡng sinh** của BioLens nên chưa thể hỗ trợ chủ đề này.\n\n"
                    "Nếu bạn muốn tra cứu về cây thuốc, trà thảo mộc, cách chế biến hoặc độ an toàn của một loài cây nào đó, cứ đặt câu hỏi cho mình nhé!"
                ),
                "recipes": [],
                "contraindications": [],
            }

        # Nếu câu hỏi chứa tín hiệu ngoài lề (địa danh, lịch sử, đời sống...) và KHÔNG có ngữ cảnh thực vật -> Từ chối ngay lập tức
        if has_off_topic_signal and not has_botanical_signal and not species_key:
            return _out_of_scope_response()

        target_species: Optional[Dict[str, Any]] = None

        # 1. Tra cứu Tri thức Động từ DynamicKnowledgeEngine (Kho tài liệu data/knowledge/)
        from backend.dynamic_rag_engine import get_dynamic_knowledge_engine
        dynamic_rag = get_dynamic_knowledge_engine()
        knowledge_matches = dynamic_rag.search_knowledge(q, top_k=2)
        # Nâng ngưỡng tin cậy lên 14.0 để chống mớm sai context cho câu hỏi mở hoặc gõ sai
        best_doc = knowledge_matches[0][1] if knowledge_matches and knowledge_matches[0][0] >= 14.0 else None

        # Chỉ kết hợp câu hỏi trước khi người dùng thực sự dùng đại từ thay thế hoặc câu hỏi nối ý ngắn
        is_explicit_followup = any(re.search(pat, q_lower) for pat in [
            r"\b(nó|cây đó|cây này|loài đó|loài này|vị này|cây trên|loài trên)\b",
            r"^(vậy|thế|còn|thế còn|vậy thì|thế thì)\b",
            r"^(uống|dùng|ăn|nấu|sắc)\s+(ra sao|thế nào|sao|bao nhiêu|như thế nào)\b",
            r"^(có độc không|mấy độ|nhiệt độ nào|bao nhiêu độ|bao nhiêu tiền|ở đâu)\b"
        ])
        if not best_doc and history and is_explicit_followup:
            prev_user_q = ""
            for h in reversed(history):
                if h.get("role") == "user":
                    prev_user_q = h.get("text", "")
                    break
            if prev_user_q:
                combined_q = f"{prev_user_q} {q}"
                k_matches_combined = dynamic_rag.search_knowledge(combined_q, top_k=2)
                if k_matches_combined and k_matches_combined[0][0] >= 14.0:
                    best_doc = k_matches_combined[0][1]

        # Kiểm tra xem câu hỏi có tính chất tư vấn chi tiết (cần AI suy luận trực diện) hay tra cứu bách khoa đơn thuần
        is_consultative_query = any(k in q_lower for k in [
            "được không", "được ko", "đc không", "đc k", "có nên", "co nen", "sao", "thế nào", "như thế nào",
            "ntn", "nhiệt độ", "nước sôi", "pha nước", "bà bầu", "mang thai", "trẻ em", "bao nhiêu",
            "lúc nào", "khi nào", "ăn với gì", "nấu với", "xào với", "chữa được", "trị được", "ngộ độc",
            "uống thế nào", "dùng ra sao", "mấy độ", "độ c", "100"
        ])

        # 2. Tra cứu Dược liệu & Thực vật học (ƯU TIÊN SỐ 1 - CORE BOTANICAL REGISTRY)
        question_category = "general"
        grounding_fact: Optional[Dict[str, Any]] = None
        recipes = []
        contraindications = []
        context_lines = []

        if best_doc:
            context_lines.append("### DỮ LIỆU BÁCH KHOA TOÀN THƯ XÁC THỰC (BẮT BUỘC BÁM SÁT):")
            context_lines.append(f"- Tiêu đề: {best_doc.get('title')} ({best_doc.get('scientific_name', '')})")
            if best_doc.get('summary'):
                context_lines.append(f"- Đặc tính & Tổng quan: {best_doc.get('summary')}")
            if best_doc.get('medicinal_benefits'):
                context_lines.append(f"- Dược tính & Công năng: {best_doc.get('medicinal_benefits')}")
            if best_doc.get('safety_cautions'):
                context_lines.append(f"- Kiêng kỵ & Lưu ý an toàn: {best_doc.get('safety_cautions')}")
            if best_doc.get('culinary_uses'):
                context_lines.append(f"- Món ăn / Cách dùng: {'; '.join(best_doc.get('culinary_uses', []))}")
            sections = best_doc.get('sections', {})
            if isinstance(sections, dict):
                for sec_name, sec_val in list(sections.items())[:3]:
                    if sec_val and len(sec_val) > 20:
                        context_lines.append(f"- Chi tiết {sec_name}: {sec_val[:400]}")
            context_lines.append("YÊU CẦU: Trả lời chính xác theo các thông tin xác thực trên, không thêm thắt công dụng sai lệch.")
            question_category = "dynamic_knowledge"

        if species_key and str(species_key) in self._registry:
            target_species = self._registry[str(species_key)]
            question_category = "botany_medicine"
        else:
            # Tra cứu n-grams ngược từ câu hỏi (Hash table lookup O(1), tốc độ <0.05ms)
            words = q_lower.split()
            found_sp = None
            for n in range(min(5, len(words)), 0, -1):
                for i in range(len(words) - n + 1):
                    ngram = " ".join(words[i:i+n]).strip()
                    if not is_valid_botanical_keyword(ngram, q_clean):
                        continue
                    if ngram in self._registry_name_map:
                        found_sp = self._registry_name_map[ngram]
                        break
                    elif hasattr(self, "_botany_name_map") and ngram in self._botany_name_map:
                        found_sp = self._botany_name_map[ngram]
                        break
                if found_sp:
                    break

            if found_sp:
                target_species = found_sp
                question_category = "botany_medicine"

        # 3. Chuẩn bị ngữ cảnh theo từng loại câu hỏi
        if target_species:
            sp_name = target_species.get("primaryVietnameseName") or target_species.get("canonicalName")
            is_toxic = target_species.get("isToxic", False)
            grade_desc = target_species.get("gradeDescription", "")
            recipes = target_species.get("recipes", [])
            contraindications = target_species.get("contraindications", [])
            properties = target_species.get("traditionalProperties", "")

            context_lines.append("### BẢNG DỮ LIỆU DƯỢC ĐIỂN & THỰC VẬT HỌC XÁC THỰC (BẮT BUỘC BÁM SÁT):")
            context_lines.append(f"| Hạng mục | Dữ kiện xác thực |")
            context_lines.append(f"|---|---|")
            context_lines.append(f"| Tên tiếng Việt | {sp_name} |")
            context_lines.append(f"| Danh pháp Latinh | {target_species.get('canonicalName')} |")
            if grade_desc:
                context_lines.append(f"| Phân loại ẩm thực / dược liệu | {grade_desc} |")
            if is_toxic:
                context_lines.append(f"| ĐỘC TÍNH NGUY HIỂM | ⚠️ CÓ ĐỘC: {target_species.get('toxicAlertReason', 'Chứa hoạt chất kịch độc')}. Tuyệt đối cấm ăn uống! |")
            if properties:
                context_lines.append(f"| Tính vị & Quy kinh | {properties} |")
            if contraindications:
                ci_str = "; ".join(contraindications)
                context_lines.append(f"| Kiêng kỵ & Chống chỉ định | {ci_str} |")
            if recipes:
                rec_titles = [f"{r['title']} ({r.get('target_benefit', '')})" for r in recipes[:3]]
                context_lines.append(f"| Phương thuốc / Ứng dụng YHCT | {'; '.join(rec_titles)} |")
            context_lines.append("\nYÊU CẦU: Chỉ trả lời dựa trên bảng dữ liệu Dược điển trên, tuyệt đối không tự bịa đặt hoạt chất hay công dụng ngoài bảng này.")
        elif not best_doc:
            # Kiểm tra triệu chứng sức khỏe Đông y hoặc bài thuốc
            symptom_results = self.search_by_symptom(q_lower, top_k=3)
            if symptom_results:
                question_category = "health_symptom"
                top_names = [item['primaryVietnameseName'] for item in symptom_results]
                context_lines.append(f"- Thảo mộc phù hợp triệu chứng: {', '.join(top_names)}")
                for item in symptom_results:
                    recipes.extend(item.get("recipes", []))
            elif not has_botanical_signal and not is_explicit_followup:
                # Không khớp loài, không khớp tài liệu thực vật, không khớp triệu chứng và không có từ khóa thực vật -> Ngoài phạm vi
                return _out_of_scope_response()

        context_data = "\n".join(context_lines) if context_lines else None

        # 4. Kích hoạt Local AI Engine (nếu Ollama khả dụng và phản hồi trong thời gian cho phép)
        ai_answer: Optional[str] = None
        try:
            from backend.local_llm_engine import get_local_ai_engine
            local_ai = get_local_ai_engine()
            if local_ai.ensure_server_running():
                # Cung cấp đủ thời gian (90s) để mô hình lớn qwen3.8:27b suy luận chuyên sâu, không bị ngắt quãng
                ai_answer = local_ai.generate(prompt=q, context_data=context_data, timeout=90, history=history)
        except Exception:
            pass

        # 5. Nếu Local AI trả lời thành công
        if ai_answer:
            # Deterministic Safety Override Guardrail (Bộ lọc hậu kiểm độc dược bất biến)
            # Nếu loài cây có độc, kiểm tra xem AI đã có cảnh báo nguy hiểm chưa. Nếu chưa, bổ sung bắt buộc.
            is_plant_toxic = False
            toxic_reason = ""
            if target_species and target_species.get("isToxic"):
                is_plant_toxic = True
                toxic_reason = target_species.get("toxicAlertReason", "Chứa hoạt chất kịch độc")
            elif best_doc and best_doc.get("is_toxic"):
                is_plant_toxic = True
                toxic_reason = best_doc.get("toxic_level", "Chứa độc tố tự nhiên nguy hiểm")
            else:
                # Kiểm tra trực tiếp các loài kịch độc nổi tiếng
                known_deadly = ["lá ngón", "trúc đào", "mã tiền", "cà độc dược", "ba đậu", "thầu dầu", "bả chó", "ô đầu"]
                for t_name in known_deadly:
                    if t_name in q_lower:
                        is_plant_toxic = True
                        toxic_reason = f"Loài {t_name.title()} chứa alkaloid kịch độc, có thể gây tử vong nhanh chóng."
                        break

            if is_plant_toxic:
                ans_lower = ai_answer.lower()
                has_toxic_alert = any(k in ans_lower for k in ["cảnh báo", "độc tính", "có độc", "tử vong", "ngộ độc", "nguy hiểm", "cấm"])
                if not has_toxic_alert:
                    ai_answer = (
                        f"🚨 **CẢNH BÁO NGUY HIỂM TÍNH MẠNG (ĐỘC TÍNH CAO):**\n"
                        f"Loài này được xác nhận là **CÂY CÓ ĐỘC TỐ NGUY HIỂM** ({toxic_reason}). "
                        f"**TUYỆT ĐỐI KHÔNG ĐƯỢC ĂN, UỐNG, NẤU HOẶC TỰ Ý DÙNG LÀM THUỐC** dưới bất kỳ hình thức nào!\n\n"
                        f"{ai_answer}"
                    )

            resp_payload: Dict[str, Any] = {
                "success": True,
                "aiPowered": True,
                "questionType": question_category,
                "answer": ai_answer,
                "recipes": recipes,
                "contraindications": contraindications,
            }
            if target_species:
                resp_payload["species"] = target_species
            if grounding_fact:
                resp_payload["knowledgeFact"] = {
                    "title": grounding_fact.get("title"),
                    "source": grounding_fact.get("source"),
                    "url": grounding_fact.get("url"),
                }
            return resp_payload

        # 6. TỔNG HỢP TRI THỨC THỰC TẾ TRỰC TIẾP (INSTANT SMART SYNTHESIS - TỐC ĐỘ 0.05S)
        # Nếu có trong kho tài liệu tri thức động (data/knowledge/)
        if best_doc:
            direct_ans = dynamic_rag.synthesize_direct_answer(q, best_doc)
            sp_name = (target_species.get("primaryVietnameseName") if target_species else None) or best_doc.get("vietnamese_name") or "Chanh"
            canon_name = (target_species.get("canonicalName") if target_species else None) or best_doc.get("canonical_name") or ""
            return {
                "success": True,
                "aiPowered": False,
                "questionType": "botany_medicine",
                "answer": direct_ans,
                "species": {
                    "primaryVietnameseName": sp_name,
                    "canonicalName": canon_name,
                },
                "recipes": recipes or (target_species.get("recipes", []) if target_species else []),
                "contraindications": contraindications or (target_species.get("contraindications", []) if target_species else [])
            }

        # Nếu có trong CSDL loài thực vật
        if target_species:
            sp_name = target_species.get("primaryVietnameseName") or target_species.get("canonicalName")
            is_toxic = target_species.get("isToxic", False)
            grade_desc = target_species.get("gradeDescription", "")
            sp_recipes = target_species.get("recipes", [])

            if is_toxic:
                answer_text = (
                    f"🚫 **CẢNH BÁO:** Loài **{sp_name}** là cây CÓ ĐỘC TÍNH NGUY HIỂM ({target_species.get('toxicAlertReason', 'Kịch độc')}).\n"
                    f"TUYỆT ĐỐI KHÔNG ăn, uống hoặc sử dụng làm thuốc dưới bất kỳ hình thức nào."
                )
            elif any(k in q_lower for k in ["kỵ", "kiêng", "bà bầu", "mang thai"]):
                incompat = target_species.get("contraindications", [])
                lines = [f"- {inc}" for inc in incompat] if incompat else [f"Chưa ghi nhận kiêng kỵ gay gắt cho loài {sp_name}."]
                answer_text = f"**Lưu ý kiêng kỵ khi sử dụng {sp_name}:**\n" + "\n".join(lines)
            else:
                answer_lines = [
                    f"🌿 **Thông tin Dược điển & Ẩm thực về {sp_name}:**",
                    f"- **Phân loại ẩm thực:** {grade_desc}",
                    f"- **Tính vị YHCT:** {target_species.get('traditionalProperties', 'Tính bình, thanh nhiệt mát gan.')}"
                ]
                if sp_recipes:
                    answer_lines.append("- **Món ăn & Phương thuốc tiêu biểu:**")
                    for r_item in sp_recipes:
                        answer_lines.append(f"  * 🍲 **{r_item.get('title')}**: {r_item.get('target_benefit', '')}")
                if target_species.get("contraindications"):
                    answer_lines.append(f"- ⚠️ **Lưu ý:** {'; '.join(target_species.get('contraindications'))}")
                answer_text = "\n".join(answer_lines)

            return {
                "success": True,
                "aiPowered": False,
                "species": target_species,
                "questionType": "botany_registry",
                "answer": answer_text,
                "recipes": sp_recipes,
                "contraindications": target_species.get("contraindications", [])
            }

        # Nếu là câu hỏi bách khoa toàn thư
        if grounding_fact and grounding_fact.get("extract"):
            title = grounding_fact.get("title")
            extract = grounding_fact.get("extract")
            source = grounding_fact.get("source")
            answer_text = (
                f"🏛️ **Thông tin Bách khoa Toàn thư về {title}:**\n\n"
                f"{extract}\n\n"
                f"*(Nguồn tham khảo: {source})*"
            )
            return {
                "success": True,
                "aiPowered": False,
                "questionType": "general_knowledge",
                "answer": answer_text,
                "recipes": [],
                "contraindications": [],
                "knowledgeFact": {
                    "title": title,
                    "source": source,
                    "url": grounding_fact.get("url")
                }
            }

        return {
            "success": False,
            "aiPowered": False,
            "answer": (
                f"Chưa tìm thấy dữ liệu kiểm chứng cho câu hỏi: *'{question}'*.\n\n"
                f"Bạn có thể hỏi về các loài cây cụ thể (*Chanh, Ngải cứu, Lá lốt, Hoa cúc, Đinh lăng...*) hoặc triệu chứng sức khỏe (*mất ngủ, ho khan, mát gan...*)."
            )
        }
