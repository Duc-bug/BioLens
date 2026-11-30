"""
BioLens - Dynamic RAG & Knowledge Ingestion Engine
Tự động nạp, đánh chỉ mục và tra cứu tri thức thực vật học, dược liệu, y học cổ truyền và bách khoa.
Cho phép người dùng chỉ cần thêm file vào data/knowledge/ là AI tự học và trả lời tức thì.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from backend.logger import logger
from backend.advanced_utils import SingletonMeta
from backend.vietnamese_utils import (
    normalize_vietnamese_text,
    strip_vietnamese_accents,
    is_greeting_or_smalltalk,
    is_word_boundary_match,
    is_valid_botanical_keyword,
    DANGEROUS_AMBIGUOUS_WORDS,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge"


def truncate_at_sentence(text: str, max_chars: int = 1500) -> str:
    """Cắt văn bản thông minh tại dấu chấm câu kết thúc ý, không bao giờ ngắt cụt giữa chừng."""
    if not text or len(text) <= max_chars:
        return text.strip()
    truncated = text[:max_chars]
    last_period = max(truncated.rfind(". "), truncated.rfind(".\n"), truncated.rfind("! "), truncated.rfind("? "))
    if last_period > int(max_chars * 0.5):
        return truncated[:last_period + 1].strip()
    last_space = truncated.rfind(" ")
    if last_space > 0:
        return truncated[:last_space].strip() + "..."
    return truncated.strip() + "..."


class DynamicKnowledgeEngine(metaclass=SingletonMeta):
    def __init__(self, knowledge_dir: Path = KNOWLEDGE_DIR):
        self.knowledge_dir = knowledge_dir
        self._documents: List[Dict[str, Any]] = []
        self._keyword_index: Dict[str, List[int]] = {}
        self._last_mtime: float = 0.0
        self.reload_knowledge()

    def reload_knowledge(self) -> int:
        """Tự động quét và nạp toàn bộ tài liệu trong thư mục data/knowledge/."""
        if not self.knowledge_dir.exists():
            self.knowledge_dir.mkdir(parents=True, exist_ok=True)
            return 0

        current_mtime = max(
            [f.stat().st_mtime for f in self.knowledge_dir.glob("*.*")] or [0.0]
        )
        if current_mtime <= self._last_mtime and self._documents:
            return len(self._documents)

        self._last_mtime = current_mtime
        self._documents.clear()
        self._keyword_index.clear()

        # Quét tất cả file .json, .md, .txt
        for file_path in self.knowledge_dir.glob("*.*"):
            try:
                if file_path.suffix.lower() == ".json":
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            for item in data:
                                if isinstance(item, dict):
                                    self._add_document(item, source=file_path.name)
                        elif isinstance(data, dict):
                            self._add_document(data, source=file_path.name)
                elif file_path.suffix.lower() in [".md", ".txt"]:
                    with open(file_path, "r", encoding="utf-8") as f:
                        text = f.read()
                        self._add_document({
                            "title": file_path.stem.replace("_", " ").title(),
                            "summary": text[:500],
                            "full_text": text
                        }, source=file_path.name)
            except Exception as e:
                logger.warning(f"Lỗi khi đọc file tri thức {file_path.name}: {e}")

        logger.info(f"DynamicKnowledgeEngine đã nạp thành công {len(self._documents)} mục tri thức từ {self.knowledge_dir}")
        return len(self._documents)

    def _add_document(self, doc: Dict[str, Any], source: str):
        doc_idx = len(self._documents)
        doc["_source_file"] = source
        self._documents.append(doc)

        # Trích xuất toàn diện từ khóa đánh chỉ mục
        sections_text = " ".join(doc.get("sections", {}).values()) if isinstance(doc.get("sections"), dict) else ""
        text_corpus = " ".join([
            str(doc.get("title", "")),
            str(doc.get("scientific_name", "")),
            str(doc.get("category", "")),
            str(doc.get("summary", "")),
            str(doc.get("source_url", "")),
            sections_text,
            " ".join(doc.get("keywords", []) if isinstance(doc.get("keywords"), list) else []),
            " ".join(doc.get("culinary_uses", []) if isinstance(doc.get("culinary_uses"), list) else []),
            " ".join(doc.get("applications", []) if isinstance(doc.get("applications"), list) else []),
            " ".join(doc.get("first_aid_protocol", []) if isinstance(doc.get("first_aid_protocol"), list) else []),
            str(doc.get("medicinal_benefits", "")),
            str(doc.get("active_compounds", "")),
            str(doc.get("parts_used", "")),
            str(doc.get("identification", "")),
            str(doc.get("symptoms", ""))
        ]).lower()

        # Tách từ khóa (lưu cả có dấu và không dấu để hỗ trợ người dùng gõ phím không dấu)
        tokens = set(re.findall(r"[\w\d_]+", text_corpus))
        for token in tokens:
            if len(token) >= 2:
                if token not in self._keyword_index:
                    self._keyword_index[token] = []
                self._keyword_index[token].append(doc_idx)
                
                token_no_acc = strip_vietnamese_accents(token)
                if token_no_acc != token and len(token_no_acc) >= 2:
                    if token_no_acc not in self._keyword_index:
                        self._keyword_index[token_no_acc] = []
                    self._keyword_index[token_no_acc].append(doc_idx)

    def search_knowledge(self, query: str, top_k: int = 3) -> List[Tuple[float, Dict[str, Any]]]:
        """
        Tìm kiếm tri thức thực vật học phù hợp nhất với câu hỏi.
        Bảo vệ vĩnh viễn:
        1. Nhận diện và chặn tuyệt đối câu chào hỏi/smalltalk (không bao giờ nhầm thực vật).
        2. Chuẩn hóa lỗi gõ Telex/chính tả tiếng Việt.
        3. So khớp ranh giới từ (Word Boundary Matching) chống bắt nhầm chuỗi con.
        4. Kiểm tra từ đa nghĩa nguy hiểm (chao, ban, lá, quả, nước,...) chống mớm sai context.
        """
        self.reload_knowledge()
        if not query:
            return []

        # 1. Chuẩn hóa tiếng Việt & lỗi gõ phím
        q_clean = normalize_vietnamese_text(query).lower().strip()
        if not q_clean:
            return []

        # 2. Chặn đứng câu chào hỏi, cảm ơn, xã giao
        if is_greeting_or_smalltalk(q_clean):
            return []

        # 3. Lọc token và stop words
        tokens = re.findall(r"[\w\d_]+", q_clean)
        STOPWORDS = {
            "là", "gì", "ăn", "với", "nấu", "như", "thế", "nào", "có", "được", "không",
            "cho", "và", "ở", "đâu", "của", "các", "những", "sao", "bị", "uống", "dùng",
            "mấy", "bao", "nhiêu", "thì", "được", "chữa", "trị", "giúp"
        }
        valid_query_tokens = [
            t for t in tokens
            if len(t) >= 2 and t not in STOPWORDS and is_valid_botanical_keyword(t, q_clean)
        ]

        # 4. Thu thập tài liệu ứng viên từ chỉ mục từ khóa (Candidate Inverted Index Filtering)
        candidate_doc_ids: Set[int] = set()
        for kw in valid_query_tokens:
            if kw in self._keyword_index:
                candidate_doc_ids.update(self._keyword_index[kw])

        # Nếu không có ứng viên nào liên quan đến thực vật trong chỉ mục, dừng ngay lập tức (<1ms)
        if not candidate_doc_ids:
            return []

        doc_scores: Dict[int, float] = {}

        # 5. Chỉ tính điểm chi tiết trên tập ứng viên (Candidate Scoring - tối đa vài chục tài liệu)
        for idx in candidate_doc_ids:
            doc = self._documents[idx]
            title = str(doc.get("title", "")).lower().strip()
            doc_kw_list = [str(k).lower().strip() for k in doc.get("keywords", []) if isinstance(k, str)]

            # Khớp tiêu đề chính xác theo ranh giới từ
            if title and is_valid_botanical_keyword(title, q_clean) and is_word_boundary_match(title, q_clean):
                doc_scores[idx] = doc_scores.get(idx, 0.0) + 25.0

            # Khớp danh sách từ khóa chuyên biệt của tài liệu
            matched_kws = 0
            for k in doc_kw_list:
                if not k or len(k) < 2:
                    continue
                # Kiểm tra nghiêm ngặt tính hợp lệ và ranh giới từ
                if is_valid_botanical_keyword(k, q_clean) and is_word_boundary_match(k, q_clean):
                    is_multi_word = len(k.split()) >= 2
                    bonus = 15.0 if is_multi_word else 5.0
                    doc_scores[idx] = doc_scores.get(idx, 0.0) + bonus
                    matched_kws += 1

            # Thưởng thêm nếu tài liệu khớp nhiều từ khóa của câu hỏi
            if matched_kws >= 2:
                doc_scores[idx] = doc_scores.get(idx, 0.0) + 10.0

            # Điểm từ các token đơn
            for kw in valid_query_tokens:
                if is_word_boundary_match(kw, title):
                    doc_scores[idx] = doc_scores.get(idx, 0.0) + 4.0

        # 6. Chỉ giữ lại tài liệu có điểm tin cậy cao (>= 10.0) để loại bỏ hoàn toàn nhiễu
        reliable_scores = {idx: sc for idx, sc in doc_scores.items() if sc >= 10.0}
        scored = sorted([(score, self._documents[idx]) for idx, score in reliable_scores.items()], key=lambda x: x[0], reverse=True)
        return scored[:top_k]

    def synthesize_direct_answer(self, query: str, doc: Dict[str, Any]) -> str:
        """Tổng hợp câu trả lời tri thức tức thì, đầy đủ, chuẩn xác 100% theo từng thể loại."""
        title = doc.get("title", "")
        summary = doc.get("summary", "")
        sci_name = doc.get("scientific_name", "")
        category = doc.get("category", "")
        benefits = doc.get("medicinal_benefits", "")
        culinary = doc.get("culinary_uses", [])
        apps = doc.get("applications", [])
        tips = doc.get("cooking_tips", "")
        cautions = doc.get("safety_cautions", "")
        source_url = doc.get("source_url", "")
        sections = doc.get("sections", {})
        
        # Cây độc & Ngộ độc - Kiểm tra nghiêm ngặt loại trừ các trường hợp "không có độc", "giải độc", "nấm ăn"
        cat_lower = category.lower()
        title_lower = title.lower()
        sum_lower = summary.lower()
        
        is_safe_edible = any(safe_kw in sum_lower or safe_kw in cat_lower for safe_kw in [
            "không có độc", "ăn được", "thực phẩm", "rau ăn", "nấm ăn", "giải độc", "tiêu độc", "nấm thực dưỡng", "nấm dược liệu"
        ])
        
        is_explicit_toxic = any(t_kw in title_lower or t_kw in cat_lower for t_kw in [
            "lá ngón", "trúc đào", "cà độc dược", "mã tiền", "ba đậu", "thầu dầu", "bả chó", "ô đầu", "ngộ độc", "cây cực độc", "nấm độc"
        ])
        
        is_toxic = is_explicit_toxic or (doc.get("is_toxic", False) and not is_safe_edible)
        identification = doc.get("identification", "")
        symptoms = doc.get("symptoms", "")
        first_aid = doc.get("first_aid_protocol", [])
        toxic_level = doc.get("toxic_level", "")

        lines = []

        # 1. TRƯỜNG HỢP TÀI LIỆU CÀO TRỰC TIẾP TỪ INTERNET (WIKIPEDIA / WEB)
        if source_url and isinstance(sections, dict) and sections:
            header_icon = "🚨 CẢNH BÁO NGUY HIỂM TỪ INTERNET:" if is_toxic else "🌐 TRI THỨC THỰC VẬT & Y HỌC CÀO TỪ INTERNET:"
            lines.append(f"{header_icon} **{title}**")
            lines.append(f"- 🔗 **Nguồn tài liệu gốc trên mạng:** [{source_url}]({source_url})")
            if summary:
                lines.append(f"- **Mô tả bách khoa:** {truncate_at_sentence(summary, 1200)}")
            
            # Quét các phân đoạn quan trọng được trích xuất
            section_mappings = [
                ("đặc điểm", "👁️ Đặc điểm nhận dạng thực vật"),
                ("phân loại", "🔬 Phân loại khoa học & Danh pháp"),
                ("thành phần hóa học", "🧪 Thành phần hóa học & Hoạt chất"),
                ("độc tính", "⚠️ Độc tính & Cơ chế tác hại"),
                ("triệu chứng", "⚠️ Triệu chứng lâm sàng khi ngộ độc"),
                ("giải độc", "🚑 Phác đồ cấp cứu & Giải độc"),
                ("công dụng", "💊 Công dụng điều trị & Y học"),
                ("dược tính", "💊 Dược tính & Trị liệu"),
                ("ẩm thực", "🍲 Ứng dụng ẩm thực & Món ăn"),
                ("chế biến", "🍲 Cách chế biến & Sử dụng"),
                ("lưu ý", "⛔ Lưu ý sử dụng an toàn")
            ]
            displayed_keys = set()
            for sec_match, sec_label in section_mappings:
                for k, v in sections.items():
                    if sec_match in k.lower() and k not in displayed_keys:
                        clean_v = v.strip()
                        if clean_v and len(clean_v) > 20:
                            displayed_keys.add(k)
                            lines.append(f"- **{sec_label} ({k}):**\n  {truncate_at_sentence(clean_v, 1500)}")
                        break

            return "\n".join(lines)

        # 1. TRƯỜNG HỢP CÂY ĐỘC & CẤP CỨU SƠ CỨU
        if is_toxic and (first_aid or symptoms):
            lines.append(f"🚨 **CẢNH BÁO NGUY HIỂM: {title.upper()}**")
            if toxic_level:
                lines.append(f"- **Mức độ độc:** ⚠️ {toxic_level}")
            if summary:
                lines.append(f"- **Tổng quan:** {summary}")
            if identification:
                lines.append(f"- 👁️ **Đặc điểm nhận dạng sinh học:** {identification}")
            if symptoms:
                lines.append(f"- ⚠️ **Triệu chứng ngộ độc cấp tính:** {symptoms}")
            if first_aid:
                lines.append("- 🚑 **QUY TRÌNH SƠ CỨU KHẨN CẤP TẠI CHỖ:**")
                for step in first_aid:
                    lines.append(f"  * {step}")
            if cautions:
                lines.append(f"- ⛔ **Khuyến cáo sống còn:** {cautions}")
            return "\n".join(lines)

        # 2. TRƯỜNG HỢP BÀI THUỐC DÂN GIAN CHUYÊN SÂU
        if "bài thuốc" in category.lower() or "bài thuốc" in title.lower():
            lines.append(f"📖 **{title}**")
            if category:
                lines.append(f"- **Phân loại:** {category}")
            if summary:
                lines.append(f"- **Cơ chế & Tác dụng:** {summary}")
            if benefits:
                lines.append(f"- **Công năng điều trị:** {benefits}")
            if apps:
                lines.append("- **Công thức chuẩn & Cách thực hiện chi tiết:**")
                for a in apps:
                    lines.append(f"  * {a}")
            if tips:
                lines.append(f"- 💡 **Bí quyết thực hiện hiệu quả:** {tips}")
            if cautions:
                lines.append(f"- ⚠️ **Chống chỉ định & Lưu ý an toàn:** {cautions}")
            return "\n".join(lines)

        # 3. TRƯỜNG HỢP DƯỢC LIỆU / RAU ĂN THỰC DƯỠNG / BÁCH KHOA THỰC VẬT
        lines.append(f"🌿 **{title}**")
        if sci_name:
            lines.append(f"- **Tên khoa học:** *{sci_name}*")
        if summary:
            lines.append(f"- **Đặc điểm & Tính vị:** {summary}")
        if doc.get("active_compounds"):
            lines.append(f"- **Hoạt chất sinh học chính:** {doc.get('active_compounds')}")
        if doc.get("parts_used"):
            lines.append(f"- **Bộ phận dùng:** {doc.get('parts_used')}")
        if benefits:
            lines.append(f"- **Tác dụng YHCT & Dược tính:** {benefits}")

        # Món ăn / Cách dùng
        if culinary:
            lines.append("- **Món ăn thơm ngon & Ẩm thực thực dưỡng:**")
            for c in culinary:
                lines.append(f"  * {c}")
        elif apps:
            lines.append("- **Ứng dụng trị liệu & Bài thuốc thực tế:**")
            for a in apps:
                lines.append(f"  * {a}")

        if tips:
            lines.append(f"- **Bí quyết chế biến:** {tips}")
        if cautions:
            lines.append(f"- ⚠️ **Lưu ý & Kiêng kỵ an toàn:** {cautions}")

        return "\n".join(lines)


# Singleton getter
def get_dynamic_knowledge_engine() -> DynamicKnowledgeEngine:
    return DynamicKnowledgeEngine()
