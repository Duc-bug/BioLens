"""
BioLens - Vietnamese NLP & Query Understanding Utilities
Xử lý ngôn ngữ tự nhiên Tiếng Việt chuyên sâu, hoạt động bền vững:
1. Chuẩn hóa lỗi gõ Telex / lỗi gõ phím tiếng Việt (chaof banj -> chào bạn, ngur -> ngủ).
2. Chuẩn hóa từ viết tắt, tiếng lóng mạng (k, ko -> không, đc, dc -> được, j -> gì).
3. Phân loại ý định người dùng (Intent Classifier: GREETING, SYSTEM_INFO, BOTANICAL_MEDICINAL, GENERAL_CHAT).
4. Kiểm tra so khớp từ nguyên vẹn (Word Boundary Matching) chống bắt nhầm từ con.
5. Danh bạ từ đa nghĩa nguy hiểm (Ambiguous Words Guard) chống biến từ thường thành tên cây.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Dict, List, Optional, Set, Tuple

# Bảng chuyển đổi ký tự có dấu cơ bản và tổ hợp Telex
TELEX_CHAR_MAP: Dict[str, str] = {
    # a
    "as": "á", "af": "à", "ar": "ả", "ax": "ã", "aj": "ạ",
    "aw": "ă", "aws": "ắ", "awf": "ằ", "awr": "ẳ", "awx": "ẵ", "awj": "ặ",
    "aa": "â", "aas": "ấ", "aaf": "ầ", "aar": "ẩ", "aax": "ẫ", "aaj": "ậ",
    # e
    "es": "é", "ef": "è", "er": "ẻ", "ex": "ẽ", "ej": "ẹ",
    "ee": "ê", "ees": "ế", "eef": "ề", "eer": "ể", "eex": "ễ", "eej": "ệ",
    # o
    "os": "ó", "of": "ò", "or": "ỏ", "ox": "õ", "oj": "ọ",
    "oo": "ô", "oos": "ố", "oof": "ồ", "oor": "ổ", "oox": "ỗ", "ooj": "ộ",
    "ow": "ơ", "ows": "ớ", "owf": "ờ", "owr": "ở", "owx": "ỡ", "owj": "ợ",
    # u
    "us": "ú", "uf": "ù", "ur": "ủ", "ux": "ũ", "uj": "ụ",
    "uw": "ư", "uws": "ứ", "uwf": "ừ", "uwr": "ử", "uwx": "ữ", "uwj": "ự",
    # i, y
    "is": "í", "if": "ì", "ir": "ỉ", "ix": "ĩ", "ij": "ị",
    "ys": "ý", "yf": "ỳ", "yr": "ỷ", "yx": "ỹ", "yj": "ỵ",
    # d
    "dd": "đ",
}

# Từ điển mở rộng chuẩn hóa gõ lỗi Telex, viết tắt, tiếng lóng mạng và thuật ngữ Y Dược / Ẩm thực
COMMON_TELEX_TYPOS: Dict[str, str] = {
    # 1. Đại từ & Giao tiếp
    "chaof": "chào", "chao": "chào", "xin chao": "xin chào", "xin chaof": "xin chào",
    "banj": "bạn", "ban": "bạn", "bn": "bạn", "b": "bạn",
    "nguwfi": "người", "nguoi": "người", "ng": "người", "ngta": "người ta",
    "mik": "mình", "mk": "mình", "mikf": "mình", "tui": "tôi", "toi": "tôi", "tooi": "tôi",
    "ad": "trợ lý", "bot": "trợ lý", "admin": "trợ lý",
    "cam on": "cảm ơn", "camr on": "cảm ơn", "cmon": "cảm ơn", "tks": "cảm ơn", "thx": "cảm ơn", "thanks": "cảm ơn",
    "tam biet": "tạm biệt", "bye": "tạm biệt", "pp": "tạm biệt",
    "alo": "alo", "hi": "hi", "hello": "hello", "helo": "hello", "ê": "ê", "e": "ê",

    # 2. Phủ định & Nghi vấn & Khẳng định
    "k": "không", "ko": "không", "khg": "không", "kg": "không", "khoong": "không", "khong": "không",
    "hok": "không", "hem": "không", "hong": "không", "hơm": "không", "hom": "không", "hổng": "không",
    "dc": "được", "đc": "được", "ddc": "được", "dduoc": "được", "dduocj": "được", "duoc": "được", "dk": "được",
    "j": "gì", "gi": "gì", "j`": "gì", "jz": "gì vậy", "j z": "gì vậy",
    "z": "vậy", "za": "vậy", "zay": "vậy", "zậy": "vậy", "vay": "vậy",
    "ntn": "như thế nào", "thees naof": "thế nào", "the nao": "thế nào", "thnao": "thế nào", "ra sao": "ra sao",
    "lms": "làm sao", "lam sao": "làm sao",
    "pk": "phải không", "fai k": "phải không", "fai ko": "phải không", "pai hok": "phải không",
    "cx": "cũng", "cug": "cũng", "cux": "cũng", "cung": "cũng",
    "r": "rồi", "roi": "rồi", "rooi": "rồi", "rui": "rồi", "rùi": "rồi", "roy": "rồi",
    "thoy": "thôi", "thoi": "thôi",
    "uk": "được", "uh": "ừ", "um": "ừ", "ukie": "được", "oke": "được", "okie": "được", "ok": "được",
    "bh": "bây giờ", "bjo": "bây giờ", "bay gio": "bây giờ", "h": "giờ",
    "hnay": "hôm nay", "hqua": "hôm qua", "hm nay": "hôm nay", "mai": "mai",
    "trc": "trước", "truoc": "trước",
    "nhiu": "nhiêu", "bao nhiu": "bao nhiêu", "bnhiu": "bao nhiêu",
    "bit": "biết", "bít": "biết", "bjt": "biết", "bieets": "biết", "biet": "biết",
    "thik": "thích", "thjk": "thích", "thich": "thích", "thích": "thích",
    "mun": "muốn", "mún": "muốn", "muon": "muốn", "muons": "muốn",

    # 3. Động từ ăn uống, bào chế, sử dụng
    "nuowcs": "nước", "nuoc": "nước",
    "ún": "uống", "un": "uống", "uon": "uống", "uongs": "uống", "uong": "uống", "uóng": "uống", "uongr": "uống", "uốn": "uống",
    "en": "ăn", "an": "ăn", "awn": "ăn", "xơi": "ăn",
    "nau": "nấu", "naus": "nấu", "luoc": "luộc", "luocj": "luộc",
    "xao": "xào", "xaof": "xào",
    "sac": "sắc", "sawcs": "sắc", "sắc": "sắc",
    "ham": "hãm", "haxm": "hãm",
    "ngam": "ngâm", "ngam ruou": "ngâm rượu",
    "pha": "pha", "fa": "pha",
    "lam": "làm", "lafm": "làm",
    "giup": "giúp", "giups": "giúp",
    "chua": "chữa", "chuax": "chữa", "tri": "trị", "dtri": "điều trị", "đtri": "điều trị",
    "hoi": "hỏi", "hoir": "hỏi", "tim": "tìm", "kiem": "kiếm", "xem": "xem", "coi": "xem",

    # 4. Triệu chứng & Bệnh lý Y học Dân tộc
    "ngur": "ngủ", "ngu": "ngủ", "mat ngu": "mất ngủ", "mat ngur": "mất ngủ", "kho ngu": "khó ngủ",
    "ddau": "đau", "dau": "đau", "nhuc": "nhức", "nhuwcs": "nhức",
    "dau dau": "đau đầu", "nhuc dau": "nhức đầu",
    "dau bung": "đau bụng", "dau da day": "đau dạ dày", "bao tu": "bao tử", "loet da day": "loét dạ dày",
    "trao nguoc": "trào ngược", "o chua": "ợ chua", "o nong": "ợ nóng",
    "dau lung": "đau lưng", "moi lung": "mỏi lưng", "moi goi": "mỏi gối", "te bi": "tê bì",
    "ho": "ho", "ho khan": "ho khan", "ho gio": "ho gió", "ho co dom": "ho có đờm",
    "rat hong": "rát họng", "viem hong": "viêm họng",
    "sot": "sốt", "soots": "sốt", "cam": "cảm", "cam cum": "cảm cúm",
    "so mui": "sổ mũi", "nghet mui": "nghẹt mũi",
    "nong": "nóng", "nong trong": "nóng trong", "nong gan": "nóng gan", "boc hoa": "bốc hỏa",
    "nhiet mieng": "nhiệt miệng", "lo mieng": "lở miệng", "mat gan": "mát gan", "thanh nhiet": "thanh nhiệt",
    "gut": "gút", "gout": "gút", "acid uric": "acid uric", "axid uric": "acid uric",
    "viem khop": "viêm khớp", "thoai hoa": "thoái hóa",
    "tieu duong": "tiểu đường", "duong huyet": "đường huyết",
    "cao huyet ap": "cao huyết áp", "ha huyet ap": "hạ huyết áp", "huyet ap": "huyết áp",
    "than": "thận", "thanj": "thận", "than yeu": "thận yếu", "tieu dem": "tiểu đêm", "tieu buot": "tiểu buốt",
    "tao bon": "táo bón", "tieu chay": "tiêu chảy", "day bung": "đầy bụng", "chuong bung": "chướng bụng", "kho tieu": "khó tiêu",
    "ba bau": "bà bầu", "mang thai": "mang thai", "co thai": "mang thai", "cho con bu": "cho con bú",
    "tre em": "trẻ em", "tre nho": "trẻ nhỏ",
    "ngo doc": "ngộ độc", "doc to": "độc tố", "doc": "độc", "kich doc": "kịch độc",
    "say ruou": "say rượu", "giai ruou": "giải rượu",

    # 5. Món ăn, Bánh ngọt, Trà & Gia vị
    "banh qui": "bánh quy", "banh quy": "bánh quy", "cookies": "bánh quy", "biscuit": "bánh quy",
    "banh": "bánh", "qui": "quy", "mon": "món", "moons": "món",
    "vs": "với", "voi": "với", "vois": "với",
    "soi": "sôi", "soois": "sôi", "do": "độ", "ddooj": "độ",
    "vao": "vào", "vaof": "vào", "oi": "ơi", "oif": "ơi",
    "la": "là", "laf": "là",
    "banh ngot": "bánh ngọt", "banh kem": "bánh kem", "banh mi": "bánh mì",
    "tra": "trà", "tra xanh": "trà xanh", "tra den": "trà đen", "tra oolong": "trà ô long",
    "tra o long": "trà ô long", "tra lai": "trà lài", "tra sen": "trà sen",
    "tra hoa cuc": "trà hoa cúc", "tra bac ha": "trà bạc hà",
    "mat ong": "mật ong", "duong phen": "đường phèn",
    "gung": "gừng", "sa": "sả", "chanh": "chanh", "tac": "tắc", "quat": "quất"
}

# Từ điển Đồng Nghĩa Thảo Dược & Dược Liệu Dân Gian Việt Nam
BOTANICAL_SYNONYMS: Dict[str, str] = {
    "tim sen": "tâm sen", "liên tâm": "tâm sen", "lien tam": "tâm sen",
    "cây thuốc cứu": "ngải cứu", "ngải diệp": "ngải cứu", "ngai diep": "ngải cứu",
    "cây nhãn lồng": "lạc tiên", "chùm bao": "lạc tiên", "nhan long": "lạc tiên", "chum bao": "lạc tiên",
    "chanh ta": "chanh", "chanh tươi": "chanh", "quả chanh": "chanh", "trái chanh": "chanh",
    "lá vang": "lá giang", "giang chua": "lá giang", "cây giang": "lá giang",
    "khôi tía": "khôi nhung", "cây khôi": "khôi nhung", "khoi tia": "khôi nhung",
    "thau rả": "chè dây", "chè hoàng gia": "chè dây", "che day": "chè dây",
    "cúc hoa": "hoa cúc", "bạch cúc": "hoa cúc", "kim cúc": "hoa cúc",
    "hòe hoa": "hoa hòe", "hòe mễ": "hoa hòe", "hoa hoe": "hoa hòe",
    "cà vạnh": "cà gai leo", "cà quánh": "cà gai leo", "ca gai leo": "cà gai leo",
    "cây gỏi cá": "đinh lăng", "nam dương sâm": "đinh lăng", "dinh lang": "đinh lăng",
    "dây muối": "dây thìa canh", "thìa canh": "dây thìa canh", "thia canh": "dây thìa canh",
    "khoan cân đằng": "dây đau xương", "day dau xuong": "dây đau xương",
    "ngải tượng": "bình vôi", "củ bình vôi": "bình vôi", "cu binh voi": "bình vôi",
    "trần bì": "vỏ quýt", "quất bì": "vỏ quýt",
    "diệp hạ châu": "chó đẻ răng cưa", "cây chó đẻ": "chó đẻ răng cưa",
    "mã đề thảo": "mã đề", "bong bóng nước": "mã đề",
    "tất bát": "lá lốt", "la lot": "lá lốt",
    "mai vàng": "mai", "hoa mai": "mai", "mơ mai": "mai",
}

# Danh sách từ ngắn, từ ngữ cảnh dễ gây nhầm lẫn nếu đứng một mình (Blacklist bắt nhầm thực vật)
DANGEROUS_AMBIGUOUS_WORDS: Set[str] = {
    "chao", "ban", "cái", "cai", "lá", "la", "cây", "cay", "hoa", "quả", "qua", "trái", "trai",
    "củ", "cu", "rễ", "re", "thân", "than", "hạt", "hat", "vỏ", "vo", "nước", "nuoc",
    "trà", "tra", "thuốc", "thuoc", "bệnh", "benh", "người", "nguoi", "ăn", "an", "uống", "uong",
    "nấu", "nau", "làm", "lam", "dùng", "dung", "cho", "với", "voi", "sao", "thế", "the",
    "nào", "nao", "gì", "gi", "được", "duoc", "không", "khong", "có", "co", "hay", "và", "va",
    "ở", "o", "đâu", "dau", "này", "nay", "kia", "bị", "bi", "ai", "tôi", "toi", "bạn", "ban",
    "em", "anh", "chị", "chi", "ơi", "oi", "rất", "rat", "nhiều", "nhieu", "ít", "it",
    "quá", "qua", "lắm", "lam", "nhé", "nhe", "nha", "nhỉ", "nhi", "ạ", "a", "dạ", "da", "vâng", "vang"
}

# Các cụm từ chào hỏi xã giao
GREETING_PATTERNS: List[str] = [
    r"^(chào|chao)(\s+(bạn|ban|ad|bot|trợ lý|tro ly|admin|mọi người|moi nguoi|ai đó|ai do))?(\s+(ơi|oi))?$",
    r"^(xin\s+(chào|chao)).*$",
    r"^(hello|hi|hey|alo|ê|hai|hế lô|helo).*$",
    r"^(bạn|ban|bot|ad)\s+(là\s+ai|la\s+ai|tên\s+(là\s+)?gì|ten\s+(la\s+)?gi).*$",
    r"^(chào|chao|hello|hi)\s+(ngày\s+mới|ngay\s+moi).*$",
    r"^(chúc|chuc)(\s+(bạn|ban))?.*$",
    r"^(cảm\s+ơn|cam\s+on|thanks|thank\s+you|tks|thx).*$",
    r"^(tạm\s+biệt|tam\s+biet|bye|goodbye|hẹn\s+gặp\s+lại|hen\s+gap\s+lai).*$",
    r"^(có\s+ai\s+(ở\s+đây|không)|co\s+ai\s+(o\s+day|khong)|ai\s+đó|ai\s+do).*$",
    r"^(chào|chao|hi|hello)\s+(bn|bạn|ad|bot|trợ lý).*(ơi|oi)?$",
]


# Bảng tra cứu giải mã Telex thuật toán
TELEX_TONE_INDEX: Dict[str, int] = {"s": 1, "f": 2, "r": 3, "x": 4, "j": 5}
VOWELS_ACCENT_TABLE: Dict[str, List[str]] = {
    "a": ["a", "á", "à", "ả", "ã", "ạ"],
    "ă": ["ă", "ắ", "ằ", "ẳ", "ẵ", "ặ"],
    "â": ["â", "ấ", "ầ", "ẩ", "ẫ", "ậ"],
    "e": ["e", "é", "è", "ẻ", "ẽ", "ẹ"],
    "ê": ["ê", "ế", "ề", "ể", "ễ", "ệ"],
    "i": ["i", "í", "ì", "ỉ", "ĩ", "ị"],
    "o": ["o", "ó", "ò", "ỏ", "õ", "ọ"],
    "ô": ["ô", "ố", "ồ", "ổ", "ỗ", "ộ"],
    "ơ": ["ơ", "ớ", "ờ", "ở", "ỡ", "ợ"],
    "u": ["u", "ú", "ù", "ủ", "ũ", "ụ"],
    "ư": ["ư", "ứ", "ừ", "ử", "ữ", "ự"],
    "y": ["y", "ý", "ỳ", "ỷ", "ỹ", "ỵ"],
}


def decode_telex_word(word: str) -> str:
    """
    Giải mã thuật toán Telex tự động cho các từ chưa bung dấu (như bieets, dduocj, cuwus, trieetj).
    Tự động chuẩn hóa dấu thanh chuẩn chính tả tiếng Việt.
    """
    if not word or len(word) < 2:
        return word

    w = word.lower()
    w = w.replace("dd", "đ")
    w = w.replace("aa", "â").replace("aw", "ă")
    w = w.replace("ee", "ê")
    w = w.replace("oo", "ô").replace("ow", "ơ")
    w = w.replace("uw", "ư")
    w = w.replace("uow", "ươ").replace("uwow", "ươ")

    tone = 0
    for t_char in ["s", "f", "r", "x", "j"]:
        if t_char in w:
            pos = w.rfind(t_char)
            # Không bóc nếu r đi sau t (tr là phụ âm ghép của tiếng Việt)
            if t_char == "r" and pos > 0 and w[pos - 1] == "t":
                continue
            # Không bóc nếu s đi sau v (vs là tiếng lóng của từ 'với')
            if t_char == "s" and pos > 0 and w[pos - 1] == "v":
                continue
            # Không bóc nếu ký tự là phụ âm đầu của từ (ví dụ 'sao', 'sen', 'rễ', 'rừng')
            if pos > 0 and (
                pos == len(w) - 1
                or w[pos - 1] in "aăâeêioôơuưy"
                or (pos < len(w) - 1 and w[pos + 1] not in "aăâeêioôơuưy")
            ):
                tone = TELEX_TONE_INDEX[t_char]
                w = w[:pos] + w[pos + 1:]
                break

    if tone > 0:
        vowel_positions = [(i, c) for i, c in enumerate(w) if c in VOWELS_ACCENT_TABLE]
        if vowel_positions:
            if len(vowel_positions) == 1:
                target_idx = vowel_positions[0][0]
            elif len(vowel_positions) == 2:
                ends_with_consonant = w[-1] not in VOWELS_ACCENT_TABLE
                target_idx = vowel_positions[1][0] if ends_with_consonant else vowel_positions[0][0]
                v_pair = "".join([v[1] for v in vowel_positions])
                if v_pair in ["oa", "oe", "uy", "ươ", "ua", "ưa", "ia"]:
                    target_idx = vowel_positions[1][0] if ends_with_consonant else vowel_positions[0][0]
            else:
                target_idx = vowel_positions[1][0]

            c = w[target_idx]
            if c in VOWELS_ACCENT_TABLE:
                accented_c = VOWELS_ACCENT_TABLE[c][tone]
                w = w[:target_idx] + accented_c + w[target_idx + 1:]

    return w


def normalize_vietnamese_text(text: str) -> str:
    """
    Chuẩn hóa văn bản tiếng Việt toàn diện như một LLM thương mại lớn:
    1. Unicode NFC chuẩn.
    2. Chuẩn hóa cụm từ viết tắt, tiếng lóng mạng, khẩu ngữ đa từ.
    3. Chuẩn hóa tên đồng nghĩa thảo dược dân gian (BOTANICAL_SYNONYMS).
    4. Sửa lỗi gõ Telex thuật toán & từ điển mở rộng.
    """
    if not text:
        return ""

    # 1. Unicode NFC
    s = unicodedata.normalize("NFC", text.strip())

    # 2. Xử lý các cụm từ gõ không dấu / lỗi Telex nguyên cụm / tiếng lóng
    phrase_replacements = {
        # Chào hỏi & Giao tiếp
        "chao ban": "chào bạn", "xin chao": "xin chào", "cam on": "cảm ơn", "tam biet": "tạm biệt",
        # Giấc ngủ & Thần kinh
        "mat ngu": "mất ngủ", "mat ngur": "mất ngủ",
        "ngur k ddc": "ngủ không được", "ngu k dc": "ngủ không được", "k ngu dc": "không ngủ được",
        "khong ngu duoc": "không ngủ được", "kho ngu wa": "khó ngủ", "kho ngu": "khó ngủ",
        # Triệu chứng
        "dau bung": "đau bụng", "dau da day": "đau dạ dày", "bao tu": "bao tử",
        "trao nguoc": "trào ngược", "o chua": "ợ chua", "o nong": "ợ nóng",
        "dau lung": "đau lưng", "moi goi": "mỏi gối", "te bi": "tê bì",
        "rat hong": "rát họng", "viem hong": "viêm họng", "ho khan": "ho khan",
        "cam cum": "cảm cúm", "so mui": "sổ mũi", "nghet mui": "nghẹt mũi",
        # Chế biến & Cách dùng
        "pha nuoc soi 100": "pha nước sôi 100", "pha nuoc soi": "pha nước sôi", "pha nuoc am": "pha nước ấm",
        "nau nuoc": "nấu nước", "sac thuoc": "sắc thuốc", "ham tra": "hãm trà",
        # Nghi vấn & Hỏi đáp
        "an dc k": "ăn được không", "an dc ko": "ăn được không", "an duoc k": "ăn được không", "an duoc ko": "ăn được không",
        "uong dc k": "uống được không", "uong dc ko": "uống được không", "uong duoc k": "uống được không", "uon dc k": "uống được không",
        "un dc k": "uống được không", "un dc ko": "uống được không",
        "co doc k": "có độc không", "co doc ko": "có độc không", "co hai k": "có hại không",
        "ba bau an dc k": "bà bầu ăn được không", "ba bau dung dc k": "bà bầu dùng được không",
        "mang thai dung dc k": "mang thai dùng được không", "cho con bu dung dc k": "cho con bú dùng được không",
        "nau voi mon gi": "nấu với món gì", "an voi mon gi": "ăn với món gì", "nau voi gi": "nấu với gì",
        "tra nao ngon": "trà nào ngon", "uong tra gi": "uống trà gì",
        "banh qui": "bánh quy", "banh quy": "bánh quy",
        # Loài cây phổ biến
        "la giang": "lá giang", "ngai cuu": "ngải cứu", "tam sen": "tâm sen", "lac tien": "lạc tiên",
        "la lot": "lá lốt", "khoi nhung": "khôi nhung", "che day": "chè dây", "ca gai leo": "cà gai leo",
        "la ngon": "lá ngón", "cay chanh": "cây chanh", "cay mai": "cây mai", "hoa mai": "hoa mai"
    }

    s_lower = s.lower()
    for p_from, p_to in phrase_replacements.items():
        if p_from in s_lower:
            s = re.sub(rf"\b{re.escape(p_from)}\b", p_to, s, flags=re.IGNORECASE)

    # 3. Chuẩn hóa tên đồng nghĩa thảo dược dân gian sang tên chuẩn Dược điển
    s_lower = s.lower()
    for syn_from, syn_to in BOTANICAL_SYNONYMS.items():
        if syn_from in s_lower:
            s = re.sub(rf"\b{re.escape(syn_from)}\b", syn_to, s, flags=re.IGNORECASE)

    # 4. Tách từ để sửa lỗi Telex, từ viết tắt và giải mã tự động
    words = s.split()
    normalized_words = []

    for w in words:
        clean_w = w.lower().strip(",.?!;:()\"'[]{}")
        # a. Kiểm tra từ điển từ lóng / Telex phổ biến
        if clean_w in COMMON_TELEX_TYPOS:
            clean_w = COMMON_TELEX_TYPOS[clean_w]
        else:
            # b. Giải mã Telex thuật toán tự động
            decoded = decode_telex_word(clean_w)
            if decoded != clean_w:
                clean_w = decoded
            elif len(clean_w) >= 3:
                # c. Sửa các đuôi Telex cơ bản nếu chưa được gõ chuẩn
                for telex_tail, vn_char in TELEX_CHAR_MAP.items():
                    if clean_w.endswith(telex_tail) and len(clean_w) > len(telex_tail):
                        clean_w = clean_w[:-len(telex_tail)] + vn_char
                        break
        normalized_words.append(clean_w)

    return " ".join(normalized_words)


def is_greeting_or_smalltalk(text: str) -> bool:
    """
    Kiểm tra xem câu hỏi có phải là câu chào hỏi, cảm ơn, xã giao thông thường không.
    Tuyệt đối không để câu chào hỏi kích hoạt tra cứu cây thuốc.
    Hỗ trợ cả câu có dấu, không dấu và gõ lỗi Telex.
    """
    if not text:
        return False

    norm = normalize_vietnamese_text(text).lower().strip()
    norm_no_acc = strip_vietnamese_accents(norm).strip()

    # Kiểm tra trực tiếp các mẫu câu
    for pat in GREETING_PATTERNS:
        if re.search(pat, norm, re.IGNORECASE) or re.search(pat, norm_no_acc, re.IGNORECASE):
            return True

    # Kiểm tra các từ chào đơn giản (cả có dấu và không dấu)
    simple_greetings = {
        "chào", "chao", "chào bạn", "chao ban", "chào trợ lý", "chao tro ly",
        "xin chào", "xin chao", "hello", "hi", "alo", "helo", "ê", "e",
        "bạn là ai", "ban la ai", "bạn tên gì", "ban ten gi",
        "cảm ơn", "cam on", "tạm biệt", "tam biet", "bye",
        "chào buổi sáng", "chao buoi sang", "chào buổi tối", "chao buoi toi",
        "chào nha", "chao nha", "ê bot", "e bot", "bot ơi", "bot oi"
    }
    if norm in simple_greetings or norm_no_acc in simple_greetings:
        return True

    return False


def strip_vietnamese_accents(text: str) -> str:
    """Loại bỏ dấu tiếng Việt để hỗ trợ tìm kiếm không dấu."""
    if not text:
        return ""
    normalized = unicodedata.normalize("NFD", text)
    stripped = re.sub(r"[\u0300-\u036f]", "", normalized)
    return stripped.replace("đ", "d").replace("Đ", "D")


def is_word_boundary_match(keyword: str, text: str, allow_accentless: bool = True) -> bool:
    """
    Kiểm tra so khớp từ nguyên vẹn (Word Boundary Matching).
    Từ khóa CHỈ được coi là khớp nếu nó đứng độc lập, không phải chuỗi con ngẫu nhiên của từ khác.
    Hỗ trợ so khớp cả dạng có dấu và không dấu nếu bật allow_accentless.
    """
    if not keyword or not text:
        return False

    kw_norm = normalize_vietnamese_text(keyword).lower().strip()
    txt_norm = normalize_vietnamese_text(text).lower()

    if not kw_norm:
        return False

    # 1. So khớp chuẩn xác có dấu với biên giới từ tiếng Việt
    pattern_accented = rf"(?<![a-zA-Z0-9àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđĐ]){re.escape(kw_norm)}(?![a-zA-Z0-9àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđĐ])"
    if re.search(pattern_accented, txt_norm):
        return True

    # 2. So khớp không dấu nếu cho phép
    if allow_accentless:
        kw_no_acc = strip_vietnamese_accents(kw_norm)
        txt_no_acc = strip_vietnamese_accents(txt_norm)
        if len(kw_no_acc) >= 3:
            pattern_no_acc = rf"(?<![a-zA-Z0-9]){re.escape(kw_no_acc)}(?![a-zA-Z0-9])"
            if re.search(pattern_no_acc, txt_no_acc):
                return True

    return False


def is_valid_botanical_keyword(kw: str, full_query: str) -> bool:
    """
    Bộ lọc an toàn: Kiểm tra xem một từ khóa có đủ điều kiện để kích hoạt tìm kiếm thảo dược hay không.
    Chống bắt nhầm từ đa nghĩa (Ambiguous Words Guard):
    - Các từ trong DANGEROUS_AMBIGUOUS_WORDS bắt buộc phải có từ định danh đi kèm ('cây', 'lá', 'hoa', 'củ',...).
    - Độ dài từ tối thiểu cho từ đơn: 3 ký tự và không nằm trong blacklist.
    """
    clean_kw = kw.strip().lower()
    if not clean_kw:
        return False

    clean_kw_no_acc = strip_vietnamese_accents(clean_kw)
    words = clean_kw.split()

    # Cụm từ >= 2 từ (như 'lạc tiên', 'thiên lý', 'hoa sen', 'lá giang') luôn hợp lệ
    if len(words) >= 2:
        return True

    # Từ đơn (1 từ):
    single_word = words[0]
    single_word_no_acc = clean_kw_no_acc

    # Nếu nằm trong danh sách từ đa nghĩa nguy hiểm (cả dạng có dấu và không dấu)
    if single_word in DANGEROUS_AMBIGUOUS_WORDS or single_word_no_acc in DANGEROUS_AMBIGUOUS_WORDS:
        # Bắt buộc trong câu hỏi phải có các từ bổ nghĩa thực vật đi liền kề
        query_norm = normalize_vietnamese_text(full_query).lower()
        valid_compounds = [
            f"cây {single_word}", f"cay {single_word_no_acc}",
            f"lá {single_word}", f"la {single_word_no_acc}",
            f"hoa {single_word}", f"hoa {single_word_no_acc}",
            f"củ {single_word}", f"cu {single_word_no_acc}",
            f"quả {single_word}", f"qua {single_word_no_acc}",
            f"trái {single_word}", f"trai {single_word_no_acc}",
            f"hạt {single_word}", f"hat {single_word_no_acc}",
            f"cỏ {single_word}", f"co {single_word_no_acc}",
            f"{single_word} rừng", f"{single_word_no_acc} rung",
            f"{single_word} đỏ", f"{single_word_no_acc} do",
            f"{single_word} trắng", f"{single_word_no_acc} trang",
        ]
        return any(is_word_boundary_match(c, query_norm, allow_accentless=True) for c in valid_compounds)

    # Từ đơn thông thường phải có độ dài tối thiểu 3 ký tự
    return len(single_word) >= 3
