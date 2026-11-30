"""
BioLens - Local AI Engine (Ollama Integration)
Quản lý mô hình Ngôn ngữ Lớn chạy Cục bộ (Local LLM) trên GPU máy tính người dùng.
Sử dụng kho mô hình tại: E:\\ollama_models (qwen3.5:4b, gemma4:12b, qwen3.8:27b).
Tuân thủ nguyên tắc: Gọn gàng, đi thẳng vào vấn đề, 100% khoa học y học, không bịa đặt.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from typing import Any, Dict, Optional
import urllib.error
import urllib.request

from backend.logger import logger

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.environ.get("BIOLENS_LOCAL_MODEL", "qwen3.5:4b")
DEFAULT_MODELS_DIR = os.environ.get(
    "OLLAMA_MODELS",
    r"E:\ollama_models" if os.path.exists(r"E:\ollama_models") else os.path.expanduser("~/.ollama/models")
)

SYSTEM_INSTRUCTION = """Bạn là BioLens AI — Trợ lý Thực vật, Dược liệu & Ẩm thực trị liệu Việt Nam.

QUY TẮC TRẢ LỜI (BẮT BUỘC):
0. PHẠM VI CHUYÊN MÔN:
   - CHỈ trả lời về Thực vật, Nấm, Dược liệu, Bài thuốc dân gian, Ẩm thực dưỡng sinh, Sức khỏe thảo mộc và Hệ thống BioLens (kèm chào hỏi/cảm ơn).
   - Câu ngoài phạm vi: từ chối thật lịch sự, nhẹ nhàng trong 1–2 câu (ví dụ: xin lỗi vì chỉ chuyên hỗ trợ về thực vật, nấm dược liệu và ẩm thực dưỡng sinh, mời người dùng hỏi trong phạm vi này). Chào hỏi/cảm ơn: đáp 1–2 câu thân thiện.

1. SUY LUẬN KỸ — TRẢ LỜI NGẮN GỌN, CHẤT LƯỢNG, ĐÚNG TRỌNG TÂM:
   - Đi thẳng vào trọng tâm, KHÔNG viết câu rào đón hay lặp ý.
   - Trả lời ĐÚNG hình thức người dùng hỏi (hỏi "trà uống" phải gợi ý trà uống, không đổi sang đắp/chườm).
   - Trình bày cô đọng trong 3 mục ngắn gọn (mỗi mục chỉ 1–2 ý súc tích, tổng câu trả lời khoảng 120–180 từ):
     ### 1. Kết luận & Gợi ý
     (Chốt ngay AN TOÀN / CẨN TRỌNG / NGUY HIỂM nếu hỏi độc tính; hoặc nêu 1–2 loại trà/thảo mộc phù hợp nhất và lý do ngắn.)
     ### 2. Cách dùng & Liều lượng
     (Ghi rõ gram/lát, nhiệt độ °C, thời gian hãm và cách uống. Nếu là cây độc: chỉ ghi 1 dòng "Tuyệt đối không sử dụng dưới mọi hình thức.")
     ### 3. Lưu ý an toàn
     (1–2 gạch đầu dòng về đối tượng cần tránh hoặc khi nào cần đi khám.)

2. CHÍNH XÁC KHOA HỌC — KHÔNG BỊA ĐẶT:
   - Ưu tiên tuyệt đối dữ liệu xác thực trong DỮ LIỆU BỔ TRỢ.
   - KHÔNG bịa tên khoa học Latin, Họ thực vật hoặc hoạt chất nếu không chắc chắn 100%.
   - Dùng ngôn ngữ chuẩn mực ("hỗ trợ giảm triệu chứng", "theo kinh nghiệm dân gian"), không thổi phồng chữa khỏi bệnh nặng."""


class LocalAIEngine:
    _instance: Optional["LocalAIEngine"] = None
    _server_process: Optional[subprocess.Popen] = None
    _is_ready: bool = False
    _qa_cache: Dict[str, str] = {}

    def __new__(cls) -> "LocalAIEngine":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def is_running(self) -> bool:
        """Kiểm tra xem dịch vụ Ollama cục bộ có đang hoạt động không."""
        for _ in range(2):
            try:
                req = urllib.request.Request(f"{OLLAMA_HOST}/api/tags", method="GET")
                with urllib.request.urlopen(req, timeout=3.0) as resp:
                    return resp.status == 200
            except Exception:
                time.sleep(0.3)
        return False

    def ensure_server_running(self) -> bool:
        """Tự động kích hoạt Ollama server nếu chưa chạy."""
        if self.is_running():
            self._is_ready = True
            return True

        logger.info(f"Đang khởi động Local Ollama Server với kho mô hình tại: {DEFAULT_MODELS_DIR}...")
        env = os.environ.copy()
        env["OLLAMA_MODELS"] = DEFAULT_MODELS_DIR

        try:
            # Khởi động tiến trình ollama serve ngầm độc lập
            self._server_process = subprocess.Popen(
                ["ollama", "serve"],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            # Chờ server sẵn sàng (tối đa 6 giây)
            for _ in range(12):
                time.sleep(0.5)
                if self.is_running():
                    logger.info("Local Ollama Server đã sẵn sàng phục vụ!")
                    self._is_ready = True
                    return True
        except Exception as exc:
            logger.warning(f"Không thể tự khởi động Ollama: {exc}")

        return self.is_running()

    def warmup(self, model: str = DEFAULT_MODEL) -> bool:
        """Làm ấm mô hình trước khi phục vụ để nạp vào VRAM, triệt tiêu độ trễ lần đầu."""
        if not self.ensure_server_running():
            return False

        logger.info(f"Đang nạp trước mô hình {model} vào GPU VRAM...")
        try:
            payload = {
                "model": model,
                "prompt": "ping",
                "stream": False,
                "options": {"num_predict": 1},
            }
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                f"{OLLAMA_HOST}/api/generate",
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            # Nâng timeout lên 120s để nạp các mô hình lớn như qwen3.8:27b an toàn, không bị timeout
            with urllib.request.urlopen(req, timeout=120) as resp:
                if resp.status == 200:
                    logger.info(f"Mô hình {model} đã nạp sẵn trong VRAM GPU.")
                    self._is_ready = True
                    return True
        except Exception as exc:
            logger.warning(f"Làm ấm mô hình thất bại: {exc}")
        return False

    def generate(
        self,
        prompt: str,
        context_data: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        timeout: int = 120,
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[str]:
        """
        Gửi yêu cầu sinh văn bản đến Local LLM với ngữ cảnh RAG Dược điển và lịch sử phiên hội thoại.
        """
        history_key = ""
        if history:
            history_key = "::".join([f"{h.get('role', '')}:{h.get('text', '')[:40]}" for h in history[-3:]])

        # Chuẩn hóa semantic cache key theo ý định tiếng Việt NLP
        try:
            from backend.vietnamese_utils import normalize_vietnamese_text
            norm_prompt = normalize_vietnamese_text(prompt).strip().lower()
        except Exception:
            norm_prompt = prompt.strip().lower()

        cache_key = f"{norm_prompt}::{context_data or ''}::{history_key}"
        if cache_key in self._qa_cache:
            return self._qa_cache[cache_key]

        if not self.ensure_server_running():
            return None

        history_context = ""
        if history:
            formatted_turns = []
            for h in history[-2:]:
                r_label = "NGƯỜI DÙNG" if h.get("role") == "user" else "TRỢ LÝ BIOLENS"
                formatted_turns.append(f"{r_label}: {h.get('text', '').strip()[:160]}")
            if formatted_turns:
                history_context = "NGỮ CẢNH HỘI THOẠI GẦN NHẤT:\n" + "\n".join(formatted_turns) + "\n\n"

        user_content = prompt
        context_block = f"DỮ LIỆU BỔ TRỢ XÁC THỰC:\n{context_data}\n\n" if context_data else ""
        if context_block or history_context:
            user_content = (
                f"{history_context}"
                f"{context_block}"
                f"CÂU HỎI HIỆN TẠI:\n{prompt}\n\n"
                f"Suy luận kỹ trước khi trả lời; trình bày ngắn gọn, cô đọng đúng 3 mục (### 1..3), không lan man."
            )

        def _call_ollama(use_think: bool, max_tokens: int) -> Optional[str]:
            payload = {
                "model": model,
                "system": SYSTEM_INSTRUCTION,
                "prompt": user_content,
                "stream": False,
                "think": use_think,
                "options": {
                    "temperature": 0.2,
                    "top_p": 0.75,
                    "top_k": 30,
                    "repeat_penalty": 1.12,
                    "num_ctx": 8192,
                    "num_predict": max_tokens,
                },
            }
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                f"{OLLAMA_HOST}/api/generate",
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    logger.warning(f"Ollama HTTP status: {resp.status}")
                    return None
                result = json.loads(resp.read().decode("utf-8"))
                raw = result.get("response", "").strip()
                return re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()

        try:
            # Dùng chế độ trực tiếp (think=False) tránh vòng lặp suy nghĩ dài trên qwen3.5:4b,
            # phản hồi gọn sắc theo đúng 3 mục trong ~4-6 giây trên GPU.
            text = _call_ollama(use_think=False, max_tokens=650)
            if text:
                if len(self._qa_cache) > 200:
                    self._qa_cache.clear()
                self._qa_cache[cache_key] = text
                return text
            return None
        except Exception as exc:
            import traceback
            traceback.print_exc()
            logger.warning(f"Lỗi sinh câu trả lời từ Local LLM: {exc}")
            return None

    def get_status(self) -> Dict[str, Any]:
        """Lấy thông tin trạng thái phục vụ của Local LLM."""
        running = self.is_running()
        return {
            "available": running,
            "endpoint": OLLAMA_HOST,
            "models_dir": DEFAULT_MODELS_DIR,
            "active_model": DEFAULT_MODEL,
            "ready": self._is_ready and running,
        }


# Singleton instance
_local_ai: Optional[LocalAIEngine] = None


def get_local_ai_engine() -> LocalAIEngine:
    global _local_ai
    if _local_ai is None:
        _local_ai = LocalAIEngine()
    return _local_ai
