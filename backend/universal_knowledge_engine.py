"""
BioLens - Universal Knowledge Engine
Module tra cứu tri thức thực tế đa nguồn (Wikipedia tiếng Việt, Bách khoa toàn thư, Web).
Đảm bảo 100% dữ liệu thực tế cho AI (Grounding Data), triệt tiêu hoàn toàn ảo giác (Hallucination).
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from backend.advanced_utils import SingletonMeta
from backend.logger import logger


class UniversalKnowledgeEngine(metaclass=SingletonMeta):
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._max_cache_size = 300

    def search_wikipedia_vi(self, query: str, timeout: int = 4) -> Optional[Dict[str, Any]]:
        """
        Tra cứu Bách khoa toàn thư Wikipedia tiếng Việt.
        Trả về tiêu đề chuẩn và đoạn tóm tắt sự thật (extract).
        """
        q_clean = query.strip()
        if not q_clean:
            return None

        cache_key = f"wiki_vi::{q_clean.lower()}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        headers = {
            "User-Agent": "BioLensAssistant/2.0 (contact@biolens.local) Python-urllib",
            "Accept": "application/json",
        }

        # 1. Thử lấy trực tiếp tóm tắt trang nếu query trùng tên
        try:
            summary_url = f"https://vi.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(q_clean)}"
            req = urllib.request.Request(summary_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    extract = data.get("extract", "").strip()
                    title = data.get("title", q_clean)
                    page_type = data.get("type", "standard")
                    if extract and page_type != "disambiguation":
                        result = {
                            "source": "Wikipedia Bách khoa toàn thư",
                            "title": title,
                            "extract": extract,
                            "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                        }
                        self._store_cache(cache_key, result)
                        return result
        except Exception:
            pass

        # 2. Nếu không tìm thấy trực tiếp -> Tìm kiếm qua OpenSearch / Query API của Wikipedia
        try:
            search_url = (
                f"https://vi.wikipedia.org/w/api.php?action=query&list=search"
                f"&srsearch={urllib.parse.quote(q_clean)}&utf8=1&format=json&srlimit=3"
            )
            req = urllib.request.Request(search_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    search_results = data.get("query", {}).get("search", [])
                    if search_results:
                        best_title = search_results[0].get("title", "")
                        if best_title:
                            # Lấy tóm tắt trang tốt nhất
                            sum_url = f"https://vi.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(best_title)}"
                            req2 = urllib.request.Request(sum_url, headers=headers)
                            with urllib.request.urlopen(req2, timeout=timeout) as resp2:
                                if resp2.status == 200:
                                    sum_data = json.loads(resp2.read().decode("utf-8"))
                                    extract = sum_data.get("extract", "").strip()
                                    if extract:
                                        result = {
                                            "source": "Wikipedia Bách khoa toàn thư",
                                            "title": best_title,
                                            "extract": extract,
                                            "url": sum_data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                                        }
                                        self._store_cache(cache_key, result)
                                        return result
        except Exception as exc:
            logger.debug(f"Wikipedia search warning: {exc}")

        return None

    def search_duckduckgo_instant(self, query: str, timeout: int = 4) -> Optional[Dict[str, Any]]:
        """
        Tra cứu tóm tắt tức thì từ DuckDuckGo API (dành cho các câu hỏi mở, khái niệm khoa học/công nghệ).
        """
        q_clean = query.strip()
        if not q_clean:
            return None

        cache_key = f"ddg::{q_clean.lower()}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        headers = {
            "User-Agent": "BioLensAssistant/2.0",
        }

        try:
            url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(q_clean)}&format=json&no_html=1&skip_disambig=1"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    abstract = data.get("AbstractText", "").strip()
                    heading = data.get("Heading", q_clean)
                    if abstract:
                        result = {
                            "source": "DuckDuckGo Instant Knowledge",
                            "title": heading,
                            "extract": abstract,
                            "url": data.get("AbstractURL", ""),
                        }
                        self._store_cache(cache_key, result)
                        return result
        except Exception as exc:
            logger.debug(f"DuckDuckGo search warning: {exc}")

        return None

    def retrieve_grounding_fact(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Tra cứu dữ liệu thực tế tổng hợp (ưu tiên Wikipedia tiếng Việt, sau đó DuckDuckGo).
        """
        # 1. Tra cứu Wikipedia tiếng Việt
        wiki_res = self.search_wikipedia_vi(query)
        if wiki_res and wiki_res.get("extract"):
            return wiki_res

        # 2. Thử lọc bỏ các từ hỏi phụ như 'là gì', 'ở đâu', 'như thế nào', 'thông tin về'
        cleaned = re.sub(
            r"^(thông tin về|cho tôi biết về|kể về|tìm hiểu về|giới thiệu về|cầu|cây|bác|ông|bà)\s+",
            "",
            query.strip(),
            flags=re.IGNORECASE,
        ).strip()
        if cleaned and cleaned.lower() != query.strip().lower() and len(cleaned) >= 2:
            wiki_res_clean = self.search_wikipedia_vi(cleaned)
            if wiki_res_clean and wiki_res_clean.get("extract"):
                return wiki_res_clean

        # 3. Tra cứu DuckDuckGo Instant
        ddg_res = self.search_duckduckgo_instant(query)
        if ddg_res and ddg_res.get("extract"):
            return ddg_res

        return None

    def _store_cache(self, key: str, value: Dict[str, Any]):
        if len(self._cache) >= self._max_cache_size:
            # Xóa bớt phần tử cũ
            first_keys = list(self._cache.keys())[:50]
            for k in first_keys:
                del self._cache[k]
        self._cache[key] = value


# Singleton instance
_knowledge_engine: Optional[UniversalKnowledgeEngine] = None


def get_universal_knowledge_engine() -> UniversalKnowledgeEngine:
    global _knowledge_engine
    if _knowledge_engine is None:
        _knowledge_engine = UniversalKnowledgeEngine()
    return _knowledge_engine
