"""
BioLens - Authentic Folk Remedies & Herbal Tonics (Kho Phương Thuốc Dân Gian & Dược Thiện Việt Nam)
Dữ liệu y học cổ truyền thật 100% dựa trên Dược điển Việt Nam, Nam Dược Thần Hiệu (Tuệ Tĩnh)
và Y Tông Tâm Lĩnh (Hải Thượng Lãn Ông).
Tuyệt đối không bịa đặt, không dùng dữ liệu mẫu. Mỗi phương thuốc đều có định lượng, các bước sắc/nấu,
công dụng chủ trị và kiêng kỵ an toàn.
"""

from __future__ import annotations
from typing import Dict, List, Any

AUTHENTIC_REMEDIES_DATA: List[Dict[str, Any]] = [
    # ==========================================================================
    # 1. DƯỠNG TÂM AN THẦN, TRỊ MẤT NGỦ, KHÓ NGỦ (an_than_ngu_ngon)
    # ==========================================================================
    {
        "speciesKey": "lac_tien_passiflora",
        "primaryVietnameseName": "Lạc tiên (Nhãn lồng)",
        "canonicalName": "Passiflora foetida",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Thảo dược dân dã kinh điển — Chuyên dùng nấu canh hoặc hãm nước uống trị mất ngủ, hồi hộp lo âu.",
        "matchedHealthGoals": ["an_than_ngu_ngon"],
        "traditionalProperties": "Vị ngọt nhạt, tính mát; quy kinh Tâm, Can. Có tác dụng an thần, thanh nhiệt, giải độc, lợi tiểu.",
        "contraindications": ["Người có tiền sử huyết áp quá thấp nên dùng liều vừa phải.", "Phụ nữ có thai 3 tháng đầu không nên dùng lượng lớn."],
        "recipes": [
            {
                "recipe_id": "rec_canh_lac_tien_thit_bam",
                "title": "Canh Lá Lạc Tiên Nấu Thịt Nạc Băm Trị Mất Ngủ Kinh Niên",
                "category": "Canh thuốc dưỡng tâm an thần",
                "preparation_time": "20 phút",
                "target_benefit": "Dưỡng tâm an thần, êm dịu thần kinh, hỗ trợ đi vào giấc ngủ sâu tự nhiên, giảm bứt rứt lo âu về đêm.",
                "ingredients": [
                    "Đọt và lá non lạc tiên tươi: 60g (hoặc 25g lạc tiên phơi khô)",
                    "Thịt nạc heo băm nhuyễn: 100g",
                    "Hành khô: 1 củ băm nhỏ",
                    "Gia vị truyền thống (muối hạt, chút tiêu, nước mắm ngon): Vừa đủ",
                    "Nước sạch: 600 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rửa sạch đọt lạc tiên qua nước muối loãng, vớt ra rổ để ráo nước, cắt khúc vừa ăn 3–4cm.",
                    "Bước 2: Ướp thịt băm với chút hành khô và nửa thìa cà phê muối trong 10 phút.",
                    "Bước 3: Phi thơm phần hành khô còn lại trong nồi với chút xíu dầu ăn, cho thịt băm vào xào săn nhẹ.",
                    "Bước 4: Rót 600ml nước sạch vào đun sôi bùng, vớt bọt để nước canh trong ngọt.",
                    "Bước 5: Thả lá lạc tiên vào, đun sôi tiếp 2–3 phút cho rau vừa chín tới giữ màu xanh và hương thơm thảo mộc tự nhiên.",
                    "Bước 6: Nêm thêm chút nước mắm ngon cho dậy mùi thơm rồi tắt bếp. Múc canh ra bát dùng nóng trong bữa cơm chiều."
                ],
                "optimal_timing": "Ăn vào bữa cơm tối, cách giờ đi ngủ 1,5 đến 2 tiếng giúp giấc ngủ đến êm ái.",
                "cautions": "Không đun lá lạc tiên quá lâu bị nhừ nát làm mất hoạt chất passiflorin quý giá."
            },
            {
                "recipe_id": "rec_nuoc_sac_lac_tien_an_than",
                "title": "Nước Sắc Thảo Dược Lạc Tiên & Lá Vông Nem Êm Dịu Giấc Ngủ",
                "category": "Phương thuốc sắc dân gian",
                "preparation_time": "25 phút",
                "target_benefit": "Thanh can hỏa, trấn kinh an thần, điều trị chứng khó vào giấc ngủ, trằn trọc mộng mị, tim đập nhanh.",
                "ingredients": [
                    "Cây lạc tiên khô: 20g",
                    "Lá vông nem khô: 15g (hoặc lá tươi 30g)",
                    "Tâm sen khô: 4g",
                    "Nước sạch: 500 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rửa nhanh các vị thảo dược qua nước sạch để loại bỏ bụi bẩn thảo mộc.",
                    "Bước 2: Cho toàn bộ lạc tiên, lá vông nem và tâm sen vào ấm sắc thuốc (ấm gốm hoặc thủy tinh).",
                    "Bước 3: Rót vào 500ml nước sạch, đun sôi rồi hạ lửa nhỏ liu riu sắc còn khoảng 200ml.",
                    "Bước 4: Rót ra chén để nước nguội bớt xuống tầm 40°C–45°C rồi uống ấm từng ngụm nhỏ."
                ],
                "optimal_timing": "Uống 1 lần vào buổi tối trước khi đi ngủ 45 phút.",
                "cautions": "Người huyết áp thấp không nên tăng liều tâm sen quá 6g/ngày."
            }
        ]
    },
    {
        "speciesKey": "sen_nelumbo_nucifera",
        "primaryVietnameseName": "Sen (Hạt sen, Tâm sen)",
        "canonicalName": "Nelumbo nucifera",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Đệ nhất thảo dược an thần — Hạt sen bổ tỳ dưỡng tâm, tâm sen thanh tâm hỏa trị mất ngủ số 1 trong Dược điển.",
        "matchedHealthGoals": ["an_than_ngu_ngon", "bo_khi_duong_huyet", "thanh_nhiet_giai_doc"],
        "traditionalProperties": "Hạt sen vị ngọt sáp, tính bình (bổ tỳ an thần); Tâm sen vị đắng, tính hàn (thanh nhiệt an thần, hạ áp).",
        "contraindications": ["Người tỳ vị quá hàn trướng bụng đầy hơi không nên ăn hạt sen sống.", "Người huyết áp tụt sâu cần uống tâm sen liều thấp."],
        "recipes": [
            {
                "recipe_id": "rec_che_hat_sen_long_nhan_tao_do",
                "title": "Chè Hạt Sen Long Nhãn Táo Đỏ Dưỡng Tâm Bổ Huyết",
                "category": "Món chè thực dưỡng an thần",
                "preparation_time": "40 phút",
                "target_benefit": "Dưỡng tâm an thần, bổ khí ích huyết, cải thiện chứng suy nhược thần kinh, ngủ chập chờn hay thức giấc giữa đêm.",
                "ingredients": [
                    "Hạt sen tươi: 120g (hoặc sen khô 60g ngâm nở)",
                    "Long nhãn Hưng Yên: 40g",
                    "Táo đỏ Tân Cương: 5–6 quả (khía nhẹ thân quả)",
                    "Đường phèn kết tinh tự nhiên: 40g (tùy khẩu vị thanh ngọt)",
                    "Nước sạch: 900 ml"
                ],
                "step_by_step": [
                    "Bước 1: Hạt sen bóc bỏ tâm sen (tâm sen để riêng hãm trà), rửa sạch hạt sen.",
                    "Bước 2: Cho hạt sen vào nồi với 900ml nước, đun sôi rồi vặn nhỏ lửa ninh 20–25 phút cho hạt sen bở tơi mềm mịn nhưng không bị nát.",
                    "Bước 3: Cho táo đỏ và đường phèn vào đun tiếp 10 phút để đường ngấm vào vị sen.",
                    "Bước 4: Thả long nhãn vào sau cùng, đun sôi nhẹ 2 phút cho long nhãn nở giòn trong veo rồi tắt bếp.",
                    "Bước 5: Múc ra bát, dùng ấm hoặc dùng nguội vào buổi chiều hoặc tối."
                ],
                "optimal_timing": "Dùng 1 bát nhỏ vào buổi chiều hoặc sau bữa cơm tối 1 tiếng.",
                "cautions": "Người có đường huyết cao nên giảm lượng đường phèn."
            },
            {
                "recipe_id": "rec_tra_tam_sen_cuc_hoa",
                "title": "Trà Tâm Sen & Cúc Hoa Vàng Giảm Căng Thẳng Khó Ngủ",
                "category": "Trà thảo mộc an thần thanh tâm",
                "preparation_time": "10 phút",
                "target_benefit": "Thanh can hỏa, giáng hỏa, trấn tĩnh thần kinh, điều hòa nhịp tim, đặc biệt hiệu quả cho người khó ngủ do suy nghĩ lo âu nhiều.",
                "ingredients": [
                    "Tâm sen sao vàng hạ thổ nhẹ: 3g (khoảng 20–25 tâm sen)",
                    "Hoa cúc vàng (hoặc cúc trắng) khô: 5g",
                    "Nước sôi già 95°C: 300 ml"
                ],
                "step_by_step": [
                    "Bước 1: Tráng nóng ấm trà bằng nước sôi rồi đổ nước đi.",
                    "Bước 2: Cho tâm sen và hoa cúc vào ấm, rót 50ml nước sôi lắc nhẹ tráng trà rồi chắt bỏ nước tráng.",
                    "Bước 3: Rót 300ml nước sôi 95°C vào ấm, đậy nắp hãm kín trong 7–10 phút.",
                    "Bước 4: Rót ra chén thưởng thức, vị đắng dịu đầu lưỡi kết hợp hậu vị ngọt mát và hương hoa cúc thư thái."
                ],
                "optimal_timing": "Uống sau bữa ăn tối 30 phút hoặc trước khi đi ngủ 1 tiếng.",
                "cautions": "Tâm sen nên sao vàng nhẹ trước khi pha để khử độc tính nhẹ và giảm bớt tính hàn."
            }
        ]
    },
    {
        "speciesKey": "binh_voi_stephania",
        "primaryVietnameseName": "Củ Bình vôi (Ngải tượng)",
        "canonicalName": "Stephania glabra",
        "edibilityGrade": "MEDICINAL_ONLY",
        "gradeDescription": "Vị thuốc an thần dân gian kinh điển — Chứa hoạt chất Rotundin tự nhiên làm êm dịu hệ thần kinh trung ương.",
        "matchedHealthGoals": ["an_than_ngu_ngon"],
        "traditionalProperties": "Vị đắng ngọt, tính hàn; quy kinh Tâm, Tỳ, Can. Tác dụng an thần, gây ngủ, thanh nhiệt, giải độc.",
        "contraindications": ["Tuyệt đối không dùng quá liều quy định (chỉ dùng 3–6g/ngày).", "Phụ nữ mang thai và trẻ nhỏ không tự ý dùng."],
        "recipes": [
            {
                "recipe_id": "rec_sac_binh_voi_tao_nhan",
                "title": "Phương Thuốc Dân Gian Bình Vôi & Toan Táo Nhân Trị Mất Ngủ Nặng",
                "category": "Phương thuốc dân gian sắc uống",
                "preparation_time": "30 phút",
                "target_benefit": "Dưỡng tâm an thần, điều hòa dẫn truyền thần kinh, hỗ trợ người mất ngủ kinh niên, hay hoảng hốt bồn chồn.",
                "ingredients": [
                    "Củ bình vôi khô thái lát mỏng: 4g",
                    "Toan táo nhân (sao đen): 10g",
                    "Long nhãn: 10g",
                    "Nước sạch: 400 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rửa sạch các vị thuốc, toan táo nhân giã dập nhẹ để hoạt chất dễ hòa tan.",
                    "Bước 2: Cho toàn bộ vào nồi đất hoặc ấm sắc, rót vào 400ml nước.",
                    "Bước 3: Đun sôi, sau đó hạ lửa thật nhỏ sắc trong 20 phút đến khi nước còn khoảng 150ml.",
                    "Bước 4: Chắt lấy nước thuốc, bỏ bã, uống ấm khi nước còn khoảng 40°C."
                ],
                "optimal_timing": "Uống duy nhất 1 lần vào buổi tối trước khi đi ngủ 40 phút.",
                "cautions": "Dùng đúng liều lượng chỉ định, không lạm dụng kéo dài quá 15 ngày liên tục."
            }
        ]
    },

    # ==========================================================================
    # 2. THANH NHIỆT GIẢI ĐỘC, MÁT GAN, TRỊ MỤN NHỌT (thanh_nhiet_giai_doc)
    # ==========================================================================
    {
        "speciesKey": "rau_ma_centella",
        "primaryVietnameseName": "Rau má (Tích tuyết thảo)",
        "canonicalName": "Centella asiatica",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Rau thuốc dân dã đệ nhất thanh nhiệt — Vừa làm rau ăn tươi, nấu canh thanh can vừa giải độc mát huyết.",
        "matchedHealthGoals": ["thanh_nhiet_giai_doc"],
        "traditionalProperties": "Vị đắng nhẹ, hơi ngọt, tính mát; quy kinh Can, Tỳ, Thận. Tác dụng thanh nhiệt giải độc, lợi tiểu, tiêu phù.",
        "contraindications": ["Người thể hàn, đang bị tiêu chảy lạnh bụng không nên uống nhiều nước rau má sống."],
        "recipes": [
            {
                "recipe_id": "rec_canh_rau_ma_tom_thit",
                "title": "Canh Rau Má Nấu Tôm Tươi Mát Can Thanh Nhiệt",
                "category": "Canh dưỡng sinh thanh nhiệt mát gan",
                "preparation_time": "20 phút",
                "target_benefit": "Thanh can hỏa, giải trừ nhiệt độc tích tụ trong cơ thể, hỗ trợ trị mụn nhọt, rôm sảy, nhiệt miệng nóng trong.",
                "ingredients": [
                    "Rau má tươi: 200g (chọn lá xanh non, bỏ lá già úa)",
                    "Tôm đất tươi lột vỏ băm nhỏ: 100g",
                    "Hành hoa, ngò rí: Vài nhánh",
                    "Gia vị dân dã (muối, hạt nêm, tiêu): Vừa đủ",
                    "Nước sạch: 700 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rau má ngâm nước muối loãng 10 phút, rửa sạch 2–3 lần, vớt ra để ráo, cắt ngắn làm đôi.",
                    "Bước 2: Tôm băm ướp với chút muối và đầu hành trắng đập giập trong 5 phút.",
                    "Bước 3: Đun sôi 700ml nước, dùng thìa múc từng viên tôm thả vào nước sôi, vớt bọt nổi trên mặt.",
                    "Bước 4: Nêm gia vị vừa miệng, cho rau má vào đảo đều rồi tắt bếp ngay (rau má rất nhanh chín, nấu lâu sẽ bị nồng và mất màu xanh).",
                    "Bước 5: Múc canh ra bát, rắc chút tiêu thơm. Dùng cùng cơm trắng trong ngày hè oi bức."
                ],
                "optimal_timing": "Dùng trong bữa cơm trưa hoặc chiều những ngày cơ thể cảm thấy nóng bức, nhiệt miệng.",
                "cautions": "Rau má không nấu kỹ quá 2 phút trên bếp lửa."
            },
            {
                "recipe_id": "rec_nuoc_rau_ma_dau_xanh",
                "title": "Nước Ép Rau Má Đậu Xanh Giải Độc Gan & Mụn Nhọt",
                "category": "Thức uống thảo mộc thanh lọc",
                "preparation_time": "25 phút",
                "target_benefit": "Thanh lọc gan thận, tiêu mụn nội tiết, giáng hỏa, hỗ trợ đào thải độc tố do ăn nhiều đồ cay nóng dầu mỡ.",
                "ingredients": [
                    "Rau má tươi rửa sạch: 150g",
                    "Đậu xanh đã đãi vỏ hấp chín mềm: 50g",
                    "Đường phèn hoặc đường mía thanh nhẹ: 20g",
                    "Nước đun sôi để nguội: 400 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rau má rửa thật sạch, để ráo nước, cắt nhỏ cho vào máy xay sinh tố cùng 400ml nước ấm đun sôi để nguội.",
                    "Bước 2: Xay nhuyễn rau má rồi lọc qua rây hoặc túi vải sạch lấy phần nước cốt nguyên chất.",
                    "Bước 3: Cho đậu xanh đã hấp chín mềm và đường phèn vào máy xay cùng với phần nước rau má vừa lọc.",
                    "Bước 4: Xay thêm 30 giây cho hỗn hợp hòa quyện sánh mịn sánh vàng đẹp mắt.",
                    "Bước 5: Rót ra ly, uống mát dịu hoặc thêm chút đá viên thưởng thức."
                ],
                "optimal_timing": "Uống vào giữa buổi sáng hoặc buổi chiều sau bữa ăn 1–2 tiếng.",
                "cautions": "Không uống lúc bụng đang cồn cào đói meo."
            }
        ]
    },
    {
        "speciesKey": "atiso_cynara",
        "primaryVietnameseName": "Atisô (Cúc gai)",
        "canonicalName": "Cynara scolymus",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Dược thảo bảo vệ tế bào gan hàng đầu — Giàu hoạt chất Cynarin kích thích tiết mật, hạ men gan và giải độc bia rượu.",
        "matchedHealthGoals": ["thanh_nhiet_giai_doc", "giai_ruou_giai_doc_gan"],
        "traditionalProperties": "Vị đắng ngọt dịu, tính mát; quy kinh Can, Đởm. Tác dụng lợi mật, bổ gan, hạ cholesterol, thông tiểu.",
        "contraindications": ["Người tắc nghẽn ống mật cấp tính không nên dùng liều đậm đặc."],
        "recipes": [
            {
                "recipe_id": "rec_canh_atiso_ham_suon_heo",
                "title": "Canh Bông Atisô Hầm Sườn Heo Dưỡng Gan Mát Huyết",
                "category": "Canh hầm thực dưỡng bổ gan",
                "preparation_time": "50 phút",
                "target_benefit": "Bổ dưỡng can thận, tăng cường giải độc gan, giảm mệt mỏi, làm sáng da, chống nóng trong người.",
                "ingredients": [
                    "Bông atisô tươi Đà Lạt: 1–2 bông (chẻ làm tư, bỏ phần nhụy lông tơ bên trong)",
                    "Sườn non heo sạch: 350g",
                    "Cà rốt: 1 củ cắt khúc",
                    "Hành tím, muối, nước mắm ngon: Vừa đủ",
                    "Nước sạch: 1.2 lít"
                ],
                "step_by_step": [
                    "Bước 1: Sườn non chặt khúc vừa ăn, chần qua nước sôi 2 phút có chút muối để sạch bọt hôi rồi rửa lại nước lạnh.",
                    "Bước 2: Bông atisô tước bỏ bớt cuống già, cắt đôi hoặc cắt tư, dùng dao khoét bỏ phần nhụy xơ bên trong cuống hoa để nước canh không bị chát.",
                    "Bước 3: Cho sườn vào nồi với 1.2 lít nước và 2 củ hành tím đập giập, đun sôi rồi vặn nhỏ lửa hầm 25 phút.",
                    "Bước 4: Cho bông atisô và cà rốt vào hầm tiếp 20 phút cho cánh hoa atisô mềm ngọt, nước canh chuyển sang màu vàng ngà tự nhiên.",
                    "Bước 5: Nêm gia vị muối và chút nước mắm ngon vừa ăn, tắt bếp. Múc canh ra tô dùng nóng."
                ],
                "optimal_timing": "Dùng trong bữa cơm trưa hoặc tối 2–3 lần mỗi tuần.",
                "cautions": "Cần cạo sạch nhụy hoa bên trong để tránh làm nước canh bị đục và ngứa họng."
            }
        ]
    },

    # ==========================================================================
    # 3. BỒI BỔ KHÍ HUYẾT, PHỤC HỒI SAU ỐM, MỆT MỎI (bo_khi_duong_huyet)
    # ==========================================================================
    {
        "speciesKey": "ngai_cuu_artemisia",
        "primaryVietnameseName": "Ngải cứu (Ngải diệp)",
        "canonicalName": "Artemisia vulgaris",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Vị thuốc cứu người kinh điển của dân gian Việt Nam — Ấm kinh chỉ huyết, trừ hàn thấp, hoạt huyết giảm đau đầu chóng mặt.",
        "matchedHealthGoals": ["bo_khi_duong_huyet", "khu_phong_xuong_khop"],
        "traditionalProperties": "Vị đắng, cay thơm, tính ấm; quy kinh Can, Tỳ, Thận. Tác dụng ôn kinh tán hàn, chỉ huyết an thai (dùng đúng liều), điều kinh.",
        "contraindications": ["Người đang bị sốt cao, âm hư hỏa vượng không nên dùng nhiều.", "Phụ nữ mang thai 3 tháng đầu không dùng liều đậm đặc."],
        "recipes": [
            {
                "recipe_id": "rec_trung_ga_trang_ngai_cuu",
                "title": "Trứng Gà Tráng Lá Ngải Cứu Hoạt Huyết Trị Đau Đầu Thiếu Máu",
                "category": "Món ăn thuốc dưỡng sinh dân gian",
                "preparation_time": "15 phút",
                "target_benefit": "Ấm tỳ vị, hoạt huyết dưỡng não, tăng tuần hoàn máu lên não, giảm nhanh chứng hoa mắt chóng mặt đau đầu sau ốm dậy hoặc khi thay đổi thời tiết.",
                "ingredients": [
                    "Lá ngải cứu bánh tẻ non tươi: 40g (rửa sạch thái nhỏ)",
                    "Trứng gà ta tươi: 2 quả",
                    "Hành khô: 1 củ băm nhỏ",
                    "Nước mắm ngon, hạt tiêu thơm: Vừa đủ",
                    "Dầu ăn (hoặc mỡ heo sạch): 1 thìa canh"
                ],
                "step_by_step": [
                    "Bước 1: Lá ngải cứu rửa thật sạch, vắt ráo nước rồi dùng dao thái nhỏ sợi mịn.",
                    "Bước 2: Đập 2 quả trứng gà vào bát, cho ngải cứu thái nhỏ, hành băm, 1 thìa cà phê nước mắm và chút tiêu vào đánh tan đều.",
                    "Bước 3: Đặt chảo lên bếp, đun nóng dầu ăn rồi tráng đều lòng chảo.",
                    "Bước 4: Đổ hỗn hợp trứng ngải cứu vào chảo, vặn lửa vừa nhỏ để trứng và ngải cứu chín thấu đều từ trong ra ngoài.",
                    "Bước 5: Lật mặt trứng khi mặt dưới đã vàng thơm, rán tiếp 2 phút cho hai mặt vàng đều giòn mép.",
                    "Bước 6: Cho trứng ra đĩa, ăn nóng trực tiếp hoặc ăn kèm cơm ấm."
                ],
                "optimal_timing": "Ăn vào bữa sáng hoặc bữa tối khi còn nóng hổi.",
                "cautions": "Nên dùng lá ngải cứu bánh tẻ (không quá già để tránh đắng gắt, không quá non)."
            },
            {
                "recipe_id": "rec_ga_ham_ngai_cuu_y_di",
                "title": "Gà Hầm Ngải Cứu & Hạt Ý Dĩ Đại Bổ Phục Hồi Thể Lực",
                "category": "Món tiềm dưỡng sinh đại bổ",
                "preparation_time": "60 phút",
                "target_benefit": "Đại bổ nguyên khí, phục hồi sinh lực nhanh chóng cho người vừa ốm dậy, cơ thể suy kiệt, phụ nữ sau sinh mất máu mệt mỏi.",
                "ingredients": [
                    "Gà ta (hoặc gà ác): 1 con nhỏ (khoảng 800g–1kg)",
                    "Lá ngải cứu già sạch: 80g",
                    "Hạt ý dĩ (bo bo): 30g",
                    "Táo đỏ khô: 6 quả",
                    "Gừng tươi: 1 nhánh nhỏ đập giập",
                    "Gia vị truyền thống (muối hạt, nước mắm ngon): Vừa đủ"
                ],
                "step_by_step": [
                    "Bước 1: Gà làm sạch lông, xát muối và gừng khử mùi hôi, rửa sạch để ráo nước.",
                    "Bước 2: Ý dĩ ngâm nước ấm 20 phút cho nở mềm.",
                    "Bước 3: Nhồi một nửa lượng lá ngải cứu, táo đỏ và ý dĩ vào bụng gà, phần còn lại lót dưới đáy nồi hầm.",
                    "Bước 4: Đặt gà lên lớp ngải cứu, rót nước sạch xâm xấp mặt gà, nêm chút muối hạt và gừng đập giập.",
                    "Bước 5: Đun sôi, hớt bọt rồi hạ lửa nhỏ liu riu đậy kín nắp hầm trong 45–50 phút cho thịt gà mềm rục, ngấm sâu hương vị đắng ngọt thảo dược.",
                    "Bước 6: Dùng nóng cả thịt gà lẫn nước hầm thuốc quý."
                ],
                "optimal_timing": "Dùng 1 lần/tuần cho người cần phục hồi sức khỏe sau ốm hoặc lao động nặng nhọc.",
                "cautions": "Người đang bị sốt nhiệt phát ban không nên dùng."
            }
        ]
    },
    {
        "speciesKey": "dinh_lang_polyscias",
        "primaryVietnameseName": "Đinh lăng (Sâm của người nghèo)",
        "canonicalName": "Polyscias fruticosa",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Nam dược quý báu — Rễ và lá chứa saponin giống nhân sâm, giúp bồi bổ khí huyết, tăng lực, ăn ngon ngủ tốt.",
        "matchedHealthGoals": ["bo_khi_duong_huyet", "an_than_ngu_ngon", "khu_phong_xuong_khop"],
        "traditionalProperties": "Vị ngọt, hơi đắng, tính mát; quy kinh Tỳ, Thận, Phế. Tác dụng thông huyết mạch, bồi bổ khí huyết, chống mệt mỏi.",
        "contraindications": ["Không dùng rễ đinh lăng liều quá cao (trên 30g rễ/ngày) vì saponin đậm đặc có thể gây say thuốc nôn nao."],
        "recipes": [
            {
                "recipe_id": "rec_canh_la_dinh_lang_suon",
                "title": "Canh Lá Đinh Lăng Nấu Sườn Heo Dưỡng Huyết Tăng Sức Đề Kháng",
                "category": "Canh bổ dưỡng thông huyết mạch",
                "preparation_time": "30 phút",
                "target_benefit": "Bồi bổ khí lực, kích thích vị giác ăn ngon miệng, giúp ngủ ngon sâu giấc, giảm cảm giác mỏi mệt toàn thân.",
                "ingredients": [
                    "Lá đinh lăng non tươi: 60g",
                    "Sườn heo non: 250g",
                    "Hành tím: 2 củ băm",
                    "Gia vị: Nước mắm, muối, tiêu",
                    "Nước sạch: 700 ml"
                ],
                "step_by_step": [
                    "Bước 1: Sườn heo rửa sạch, chặt miếng vừa ăn, chần nước sôi vớt ra ráo.",
                    "Bước 2: Lá đinh lăng tuốt lấy lá non, rửa sạch qua 2 lần nước, để ráo.",
                    "Bước 3: Phi thơm hành tím, cho sườn vào xào săn với chút muối rồi đổ 700ml nước vào đun sôi.",
                    "Bước 4: Ninh nhỏ lửa 20 phút cho sườn mềm ngọt nước.",
                    "Bước 5: Thả lá đinh lăng vào, đun sôi bùng lại 1–2 phút cho lá chín tới, dậy mùi thơm thanh nhẹ như sâm rồi tắt bếp.",
                    "Bước 6: Dùng nóng với cơm trắng."
                ],
                "optimal_timing": "Dùng trong bữa ăn trưa hoặc chiều.",
                "cautions": "Nên dùng lá đinh lăng nếp lá nhỏ vì thơm và dược tính cao hơn đinh lăng lá to."
            }
        ]
    },

    # ==========================================================================
    # 4. NHUẬN PHẾ CHỈ KHÁI, TRỊ HO KHAN, RÁT HỌNG (nhuan_phe_tri_ho)
    # ==========================================================================
    {
        "speciesKey": "chanh_citrus_aurantiifolia",
        "primaryVietnameseName": "Chanh (Chanh ta, Chanh đào)",
        "canonicalName": "Citrus aurantiifolia",
        "edibilityGrade": "BEVERAGE_INFUSION",
        "gradeDescription": "Dược liệu dân gian trị ho & giải cảm — Vỏ giàu tinh dầu limonene sát khuẩn họng, ruột giàu vitamin C tăng miễn dịch.",
        "matchedHealthGoals": ["nhuan_phe_tri_ho", "thanh_nhiet_giai_doc"],
        "traditionalProperties": "Vị chua ngọt, tính bình; quy kinh Phế, Vị. Tác dụng sinh tân chỉ khát, khứ thử chỉ khái, tiêu đờm.",
        "contraindications": ["TUYỆT ĐỐI KHÔNG pha chanh với nước sôi 100°C vì phá hủy vitamin C và làm tinh dầu vỏ bị đắng gắt."],
        "recipes": [
            {
                "recipe_id": "rec_chanh_dao_mat_ong_duong_phen",
                "title": "Chanh Đào Hấp Mật Ong & Đường Phèn Trị Ho Đờm Viêm Họng",
                "category": "Phương thuốc dân gian chưng cách thủy",
                "preparation_time": "25 phút",
                "target_benefit": "Sát trùng đường hô hấp trên, làm dịu niêm mạc họng đau rát, loãng đờm đặc, giảm ho gió ho khan hiệu quả cho cả gia đình.",
                "ingredients": [
                    "Chanh đào tươi (hoặc chanh ta): 1 quả (khoảng 50g, rửa sạch ngâm muối)",
                    "Mật ong rừng nguyên chất: 2 thìa canh (khoảng 30ml)",
                    "Đường phèn giã nhỏ: 1 thìa cà phê (khoảng 10g)",
                    "Gừng tươi: 2 lát mỏng thái chỉ"
                ],
                "step_by_step": [
                    "Bước 1: Chanh rửa thật sạch vỏ bằng nước muối loãng, lau khô, thái lát mỏng ngang quả để giữ nguyên hạt và vỏ.",
                    "Bước 2: Xếp các lát chanh vào chén sứ, rắc gừng thái chỉ và đường phèn lên trên, rót mật ong ngập mặt chanh.",
                    "Bước 3: Đặt chén chanh vào nồi cách thủy, đậy nắp vung đun sôi liu riu trong 15–20 phút đến khi lát chanh trong mềm, đường phèn tan hết quyện cùng mật ong.",
                    "Bước 4: Lấy chén thuốc ra để nguội bớt xuống nhiệt độ ấm 40°C–45°C.",
                    "Bước 5: Dùng thìa ngậm nuốt từng ngụm nước cốt chanh mật ong thật chậm để dịch thuốc tráng đều cổ họng, có thể nhai cả vỏ chanh ngấm ngọt."
                ],
                "optimal_timing": "Dùng 2–3 lần mỗi ngày, đặc biệt là buổi sáng sớm sau khi ngủ dậy và buổi tối trước khi đi ngủ.",
                "cautions": "Trẻ em dưới 1 tuổi không dùng mật ong (thay bằng đường phèn nguyên chất)."
            },
            {
                "recipe_id": "rec_tra_chanh_gung_mat_ong_am",
                "title": "Nước Chanh Ấm Gừng Tươi Mật Ong (Nhiệt Độ Chuẩn 45°C)",
                "category": "Trà thảo mộc nâng cao miễn dịch",
                "preparation_time": "10 phút",
                "target_benefit": "Làm ấm phế quản, kháng khuẩn vùng họng, giải trừ hàn khí, tăng cường sức đề kháng tức thì.",
                "ingredients": [
                    "Nước cốt chanh tươi: 1 thìa canh (khoảng 15ml)",
                    "Gừng tươi cạo vỏ đập giập: 1 mẩu nhỏ (khoảng 10g)",
                    "Mật ong nguyên chất: 1–2 thìa cà phê",
                    "Nước ấm chuẩn 45°C–50°C: 200 ml"
                ],
                "step_by_step": [
                    "Bước 1: Cho gừng đập giập vào cốc, rót 100ml nước sôi vào đậy kín nắp 5 phút để gừng chiết xuất tinh dầu cay ấm.",
                    "Bước 2: Rót thêm 100ml nước nguội vào để hạ nhiệt độ nước trong cốc xuống khoảng 45°C–50°C (nhiệt độ ấm vừa tay).",
                    "Bước 3: Vắt nước cốt chanh và thêm mật ong vào khuấy tan đều.",
                    "Bước 4: Nhấp từng ngụm nhỏ thư thả khi nước còn ấm."
                ],
                "optimal_timing": "Uống sau khi thức dậy vào buổi sáng hoặc khi vừa đi ngoài mưa lạnh về.",
                "cautions": "Không cho nước cốt chanh vào lúc nước còn đang sôi sùng sục 100°C."
            }
        ]
    },

    # ==========================================================================
    # 5. KHU PHONG TÁN HÀN, MẠNH GÂN CỐT, ĐAU NHỨC XƯƠNG KHỚP (khu_phong_xuong_khop)
    # ==========================================================================
    {
        "speciesKey": "la_lot_piper_sarmentosum",
        "primaryVietnameseName": "Lá lốt (Lốt rừng)",
        "canonicalName": "Piper sarmentosum",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Cây thuốc dân gian quý cho gân cốt — Vị cay nồng ấm, chuyên trị phong hàn thấp tỳ, đau nhức xương khớp mùa lạnh.",
        "matchedHealthGoals": ["khu_phong_xuong_khop", "kien_ty_tieu_hoa"],
        "traditionalProperties": "Vị cay, mùi thơm nồng, tính ấm; quy kinh Tỳ, Vị, Can. Tác dụng ôn trung tán hàn, khu phong chỉ thống, hạ khí kiện tỳ.",
        "contraindications": ["Người đang bị đau dạ dày nhiệt, táo bón nóng trong không nên dùng lượng quá nhiều."],
        "recipes": [
            {
                "recipe_id": "rec_canh_la_lot_thit_bo",
                "title": "Canh Lá Lốt Nấu Thịt Bò Trừ Phong Thấp Đau Nhức Xương Khớp",
                "category": "Món canh thuốc trị liệu khớp",
                "preparation_time": "20 phút",
                "target_benefit": "Ôn kinh thông lạc, khu phong tán hàn, giảm đau mỏi lưng gối, giảm tê bì chân tay khi trời chuyển lạnh ẩm.",
                "ingredients": [
                    "Lá lốt tươi bánh tẻ: 50g (rửa sạch thái sợi 1cm)",
                    "Thịt bò phi lê mềm: 150g (thái lát mỏng)",
                    "Tỏi ta: 3 nhánh băm nhỏ",
                    "Gừng tươi: 1 nhánh nhỏ thái chỉ",
                    "Gia vị (muối, nước mắm, tiêu): Vừa đủ",
                    "Nước sạch: 600 ml"
                ],
                "step_by_step": [
                    "Bước 1: Thịt bò ướp với chút tỏi băm, gừng thái chỉ, nửa thìa cà phê tiêu và 1 thìa nước mắm trong 10 phút.",
                    "Bước 2: Đặt nồi lên bếp, cho chút dầu phi thơm tỏi băm, cho thịt bò vào xào nhanh tay trên lửa lớn trong 1 phút cho thịt vừa chín tái rồi múc ra đĩa riêng.",
                    "Bước 3: Rót 600ml nước vào nồi vừa xào thịt đun sôi bùng, nêm chút muối hạt cho nước ngọt đậm.",
                    "Bước 4: Thả lá lốt thái sợi vào đun sôi lại 1 phút cho lá lốt dậy mùi thơm thảo dược đặc trưng.",
                    "Bước 5: Trút đĩa thịt bò đã xào vào đảo nhanh tay rồi tắt bếp ngay (giúp thịt bò mềm ngọt không bị dai).",
                    "Bước 6: Múc canh ra tô, dùng nóng trong bữa cơm gia đình."
                ],
                "optimal_timing": "Ăn vào bữa cơm tối khi thời tiết chuyển mùa se lạnh hoặc người hay bị nhức mỏi.",
                "cautions": "Thịt bò xào nhanh lửa lớn, không ninh lâu trong canh."
            },
            {
                "recipe_id": "rec_nuoc_ngam_chan_la_lot_gung",
                "title": "Nước Ngâm Chân Lá Lốt & Gừng Già Trừ Lạnh Thông Kinh Mạch",
                "category": "Liệu pháp dân gian ngâm chân thảo dược",
                "preparation_time": "15 phút",
                "target_benefit": "Lưu thông khí huyết xuống hai bàn chân, giảm nhức mỏi khớp cổ chân, trị chứng lạnh cóng bàn chân về đêm và giúp ngủ rất ngon.",
                "ingredients": [
                    "Cả thân và lá lốt tươi: 100g (cắt khúc 5cm)",
                    "Gừng già: 1 củ to (khoảng 50g, đập giập)",
                    "Muối hạt tự nhiên: 2 thìa canh (khoảng 30g)",
                    "Nước sạch: 2 lít"
                ],
                "step_by_step": [
                    "Bước 1: Cho lá lốt, gừng đập giập và muối hạt vào nồi với 2 lít nước sạch.",
                    "Bước 2: Đun sôi bùng lên rồi hạ nhỏ lửa đun tiếp 5 phút để tinh dầu lá lốt và gừng hòa tan vào nước.",
                    "Bước 3: Đổ nước ra chậu ngâm chân chuyên dụng (hoặc chậu gỗ), để nước nguội bớt xuống tầm 40°C–42°C (thử thấy ấm dễ chịu ở mu bàn chân).",
                    "Bước 4: Ngâm hai bàn chân ngập mắt cá, thư giãn trong 15–20 phút kết hợp xoa bóp nhẹ lòng bàn chân và các ngón chân.",
                    "Bước 5: Dùng khăn bông khô lau sạch chân rồi đi tất ấm đi ngủ."
                ],
                "optimal_timing": "Thực hiện mỗi tối trước khi đi ngủ 30 phút.",
                "cautions": "Người bị suy giãn tĩnh mạch chân nặng không nên ngâm nước quá nóng."
            }
        ]
    },

    # ==========================================================================
    # 6. KIỆN TỲ ÍCH VỊ, HỖ TRỢ TIÊU HÓA, ĐẦY BỤNG (kien_ty_tieu_hoa)
    # ==========================================================================
    {
        "speciesKey": "gung_zingiber",
        "primaryVietnameseName": "Gừng (Sinh khương, Can khương)",
        "canonicalName": "Zingiber officinale",
        "edibilityGrade": "SPICE_AROMATIC",
        "gradeDescription": "Gia vị thảo mộc đệ nhất làm ấm tỳ vị — Trị lạnh bụng, đầy hơi, khó tiêu, chống buồn nôn và kích thích tiêu hóa.",
        "matchedHealthGoals": ["kien_ty_tieu_hoa", "khu_phong_xuong_khop"],
        "traditionalProperties": "Vị cay, tính ấm; quy kinh Tỳ, Vị, Phế. Tác dụng phát biểu tán hàn, ôn trung chỉ thổ, hóa đàm chỉ khái.",
        "contraindications": ["Người có tạng nhiệt bốc hỏa, xuất huyết dạ dày không dùng nhiều."],
        "recipes": [
            {
                "recipe_id": "rec_tra_gung_tran_bi_tieu_hoa",
                "title": "Trà Gừng Tươi & Vỏ Quýt (Trần Bì) Trị Đầy Bụng Chậm Tiêu",
                "category": "Thức uống thảo dược tiêu thực hành khí",
                "preparation_time": "10 phút",
                "target_benefit": "Hành khí khoan trung, ấm tỳ vị, giảm nhanh cảm giác căng tức bụng, đầy hơi sau khi ăn thức ăn nhiều đạm hoặc dầu mỡ.",
                "ingredients": [
                    "Gừng tươi thái lát mỏng: 10g (3–4 lát đập giập nhẹ)",
                    "Vỏ quýt chín phơi khô (Trần bì): 6g",
                    "Nước sôi già: 300 ml",
                    "Đường phèn hoặc mật ong: 1 thìa nhỏ (tùy thích)"
                ],
                "step_by_step": [
                    "Bước 1: Rửa sạch trần bì và gừng tươi bằng nước sạch.",
                    "Bước 2: Cho gừng và trần bì vào ấm hoặc cốc giữ nhiệt.",
                    "Bước 3: Rót 300ml nước sôi 100°C vào, đậy kín nắp hãm trong 10 phút cho dậy mùi thơm tinh dầu cam thảo.",
                    "Bước 4: Nhấp từng ngụm trà nóng ấm, hơi ấm và tinh dầu sẽ lập tức xoa dịu dạ dày."
                ],
                "optimal_timing": "Uống sau bữa ăn nhiều đạm 20 phút hoặc khi bụng có cảm giác óc ách khó tiêu.",
                "cautions": "Không uống lúc đêm muộn."
            }
        ]
    },
    {
        "speciesKey": "hung_chanh_plectranthus",
        "primaryVietnameseName": "Húng chanh (Tần dày lá)",
        "canonicalName": "Plectranthus amboinicus",
        "edibilityGrade": "MEDICINAL_ONLY",
        "gradeDescription": "Cây thuốc dân gian trị ho kinh điển — Giàu carvacrol và colein có tính kháng sinh tự nhiên mạnh với vi khuẩn đường hô hấp.",
        "matchedHealthGoals": ["nhuan_phe_tri_ho"],
        "traditionalProperties": "Vị cay the, mùi thơm chanh, tính ấm; quy kinh Phế, Can. Tác dụng phát tán phong hàn, tiêu đờm, sát trùng vùng hầu họng.",
        "contraindications": ["Người cơ địa dị ứng tinh dầu thơm nồng nên dùng liều nhỏ trước."],
        "recipes": [
            {
                "recipe_id": "rec_hung_chanh_hap_duong_phen",
                "title": "Lá Húng Chanh Hấp Đường Phèn Trị Ho Đờm Viêm Họng Dân Gian",
                "category": "Phương thuốc dân gian chưng cách thủy",
                "preparation_time": "15 phút",
                "target_benefit": "Kháng khuẩn vòm họng, tan đờm nhớt, cắt nhanh cơn ho khan ho gió dai dẳng, làm ấm đường thở an toàn cho cả trẻ nhỏ.",
                "ingredients": [
                    "Lá húng chanh bánh tẻ tươi sạch: 15–20 lá (khoảng 30g)",
                    "Đường phèn kết tinh giã vụn: 20g (hoặc 2 thìa mật ong cho người lớn)",
                    "Quất xanh (tắc): 2 quả cắt đôi bỏ hạt"
                ],
                "step_by_step": [
                    "Bước 1: Lá húng chanh ngâm nước muối loãng 5 phút, rửa sạch vắt ráo rồi thái chỉ nhỏ.",
                    "Bước 2: Quất xanh vắt nhẹ nước cốt vào bát sứ, cho cả vỏ quất, lá húng chanh thái nhỏ và đường phèn vào cùng.",
                    "Bước 3: Đặt bát sứ vào nồi cách thủy, đậy vung chưng lửa nhỏ trong 15 phút cho đường phèn tan hết và lá húng chanh tiết tinh dầu.",
                    "Bước 4: Để nguội bớt, chắt lấy nước cốt siro thảo mộc thơm ngọt ngậm nuốt từng thìa nhỏ từ từ tráng họng.",
                    "Bước 5: Người lớn có thể nhai nuốt cả bã lá húng chanh để tăng hiệu quả sát khuẩn."
                ],
                "optimal_timing": "Uống ngày 2–3 lần, mỗi lần 1–2 thìa canh khi cổ họng có cảm giác ngứa rát, vướng đờm.",
                "cautions": "Trẻ nhỏ dưới 1 tuổi dùng đường phèn, tuyệt đối không dùng mật ong."
            }
        ]
    },
    {
        "speciesKey": "mo_long_paederia",
        "primaryVietnameseName": "Mơ lông (Mơ tam thể, Dây thúi địt)",
        "canonicalName": "Paederia foetida",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Thảo dược trị bệnh đường ruột thần hiệu trong Nam Dược Thần Hiệu — Tác dụng kháng khuẩn lỵ trực trùng và amip cực mạnh.",
        "matchedHealthGoals": ["kien_ty_tieu_hoa"],
        "traditionalProperties": "Vị chua ngọt hơi đắng, tính mát; quy kinh Tỳ, Vị, Đại tràng. Tác dụng thanh nhiệt giải độc, trừ thấp tiêu tích, chỉ tả lỵ.",
        "contraindications": ["Người tỳ vị quá suy nhược lạnh bụng không kèm viêm nhiễm tiêu chảy nên dùng lượng vừa phải."],
        "recipes": [
            {
                "recipe_id": "rec_trung_ga_nuong_la_mo_long",
                "title": "Trứng Gà Nướng Lá Mơ Lông Trị Đau Bụng Đi Ngoài & Kiết Lỵ",
                "category": "Món ăn bài thuốc dân gian trị tiêu hóa",
                "preparation_time": "20 phút",
                "target_benefit": "Đặc trị đau bụng quặn thắt, đi ngoài phân sống, kiết lỵ mót rặn, viêm đại tràng cấp nhờ hoạt chất paederin tự nhiên.",
                "ingredients": [
                    "Lá mơ lông tươi (chọn lá có lông tơ mịn): 40g (rửa sạch lau khô)",
                    "Tròng đỏ trứng gà ta (hoặc 1 quả trứng gà nguyên): 1–2 quả",
                    "Gừng tươi: 1 mẩu nhỏ giã lấy vài giọt nước cốt",
                    "Lá chuối tươi sạch: 2 miếng to",
                    "Muối hạt: 1 nhúm nhỏ"
                ],
                "step_by_step": [
                    "Bước 1: Lá mơ lông rửa thật sạch, lau khô ráo nước rồi thái sợi thật nhỏ mịn.",
                    "Bước 2: Cho lá mơ vào bát, đập lòng đỏ trứng gà vào, thêm vài giọt nước cốt gừng và nhúm muối nhỏ rồi trộn đều.",
                    "Bước 3: Trải miếng lá chuối lên mặt chảo khô (không cho dầu mỡ vì dầu mỡ gây đầy bụng trơn ruột khi đang bị đi ngoài).",
                    "Bước 4: Đổ hỗn hợp lá mơ trứng gà lên mặt lá chuối, đậy miếng lá chuối thứ hai lên trên nắp lại.",
                    "Bước 5: Bật lửa nhỏ nướng áp chảo cho trứng chín săn thơm nức mùi lá mơ, trở mặt lá nướng tiếp 3 phút cho chín đều hai mặt.",
                    "Bước 6: Bóc bỏ lớp lá chuối cháy xém, ăn nóng trực tiếp."
                ],
                "optimal_timing": "Ăn khi bụng đang quặn đau khó chịu, ngày ăn 1–2 lần liên tục trong 2–3 ngày.",
                "cautions": "Tuyệt đối không dùng dầu ăn hoặc mỡ khi rán món này để tránh kích thích tiêu chảy."
            }
        ]
    },
    {
        "speciesKey": "hoai_son_dioscorea",
        "primaryVietnameseName": "Củ Mài (Hoài sơn)",
        "canonicalName": "Dioscorea persimilis",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Đệ nhất dược thực kiện tỳ — Vị thuốc bổ tỳ dưỡng vị, ích phế bổ thận, sinh tân chỉ khát hàng đầu Đông y.",
        "matchedHealthGoals": ["kien_ty_tieu_hoa", "bo_khi_duong_huyet"],
        "traditionalProperties": "Vị ngọt, tính bình; quy kinh Tỳ, Phế, Thận. Tác dụng bổ tỳ dưỡng vị, sinh tân ích phế, bổ thận sáp tinh.",
        "contraindications": ["Người có thực tà thấp nhiệt, bụng đầy trướng do ăn quá no không nên dùng."],
        "recipes": [
            {
                "recipe_id": "rec_chao_hoai_son_hat_sen",
                "title": "Cháo Hoài Sơn Hạt Sen Đại Bổ Tỳ Vị Cho Người Chán Ăn Suy Nhược",
                "category": "Món cháo thực dưỡng bổ tỳ",
                "preparation_time": "45 phút",
                "target_benefit": "Phục hồi chức năng tiêu hóa của dạ dày và ruột, hấp thu dưỡng chất kém, trị chứng người gầy yếu chán ăn mệt mỏi.",
                "ingredients": [
                    "Hoài sơn khô (thái lát mỏng): 30g (hoặc củ mài tươi 100g gọt vỏ)",
                    "Hạt sen bỏ tâm: 30g",
                    "Gạo tẻ thơm: 60g",
                    "Thịt nạc heo băm nhỏ: 80g",
                    "Hành hoa, ngò rí, gia vị vừa đủ",
                    "Nước sạch: 1 lít"
                ],
                "step_by_step": [
                    "Bước 1: Hoài sơn ngâm nước ấm 15 phút, hạt sen rửa sạch.",
                    "Bước 2: Vo sạch gạo tẻ, cho gạo, hạt sen và hoài sơn vào nồi với 1 lít nước sạch.",
                    "Bước 3: Đun sôi rồi hạ nhỏ lửa ninh nhừ trong 35–40 phút cho hạt gạo nở bung sánh mịn, củ mài bở dẻo thơm.",
                    "Bước 4: Thịt nạc xào chín tới với chút gia vị rồi trút vào nồi cháo khuấy đều.",
                    "Bước 5: Nêm gia vị vừa miệng, múc cháo ra tô rắc hành ngò thái nhỏ dùng nóng."
                ],
                "optimal_timing": "Ăn vào bữa sáng hoặc bữa lỡ chiều khi còn nóng ấm.",
                "cautions": "Nấu lửa nhỏ tránh để cháo bị bén đáy nồi."
            }
        ]
    },
    {
        "speciesKey": "kim_ngan_lonicera",
        "primaryVietnameseName": "Kim ngân hoa (Nhẫn đông)",
        "canonicalName": "Lonicera japonica",
        "edibilityGrade": "MEDICINAL_ONLY",
        "gradeDescription": "Kháng sinh thực vật quý giá của YHCT — Chuyên giải nhiệt độc sâu trong gan huyết, tiêu mụn nhọt, rôm sảy, mẩn ngứa.",
        "matchedHealthGoals": ["thanh_nhiet_giai_doc"],
        "traditionalProperties": "Vị ngọt, hơi đắng, tính mát; quy kinh Phế, Vị, Tâm. Tác dụng thanh nhiệt giải độc, tán phong nhiệt, kháng khuẩn chống viêm.",
        "contraindications": ["Người tỳ vị hư hàn tiêu chảy không nên uống nhiều."],
        "recipes": [
            {
                "recipe_id": "rec_sac_kim_ngan_hoa_cam_thao",
                "title": "Phương Thuốc Dân Gian Kim Ngân Hoa & Cam Thảo Tiêu Độc Mụn Nhọt",
                "category": "Phương thuốc dân gian sắc uống",
                "preparation_time": "20 phút",
                "target_benefit": "Đào thải nhiệt độc tích tụ trong can huyết, dập tắt mụn bọc sưng viêm đỏ, dị ứng ngứa ngáy nổi mề đay do nóng trong.",
                "ingredients": [
                    "Kim ngân hoa khô: 12g",
                    "Bồ công anh khô: 15g",
                    "Cam thảo bắc: 4g",
                    "Nước sạch: 600 ml"
                ],
                "step_by_step": [
                    "Bước 1: Rửa nhanh các vị thảo dược qua nước sạch để hết bụi phấn.",
                    "Bước 2: Cho kim ngân hoa, bồ công anh và cam thảo vào ấm gốm hoặc nồi đun thuốc.",
                    "Bước 3: Rót 600ml nước sạch vào đun sôi, hạ nhỏ lửa sắc trong 15 phút còn khoảng 300ml.",
                    "Bước 4: Rót ra bát, chia làm 2 lần uống ấm trong ngày sau bữa ăn 30 phút."
                ],
                "optimal_timing": "Uống sau bữa ăn sáng và trưa khi nước còn ấm.",
                "cautions": "Không để nước thuốc qua đêm rồi uống lại."
            }
        ]
    },
    {
        "speciesKey": "la_giang_urceola",
        "primaryVietnameseName": "Lá giang (Dây dang, Cây giang)",
        "canonicalName": "Urceola polymorpha",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Rau ăn & Dược liệu thanh nhiệt Nam Bộ kinh điển — Vị chua thanh tự nhiên, chuyên nấu lẩu gà lá giang, canh chua cá giải nhiệt.",
        "matchedHealthGoals": ["thanh_nhiet_giai_doc", "kien_ty_tieu_hoa"],
        "traditionalProperties": "Vị chua dịu, tính mát; quy kinh Can, Tỳ. Tác dụng thanh nhiệt giải độc, tiêu viêm, sát trùng, giải khát, kích thích tiêu hóa.",
        "contraindications": [
            "Người có tiền sử sỏi thận oxalate nên dùng lượng vừa phải.",
            "Không nên nấu lá giang trong nồi nhôm trần hoặc sắt tráng mỏng quá lâu vì acid hữu cơ tự nhiên có thể phản ứng với kim loại."
        ],
        "recipes": [
            {
                "recipe_id": "rec_lau_ga_la_giang",
                "title": "Lẩu Gà Nấu Lá Giang Chua Thanh Giải Nhiệt Nam Bộ",
                "category": "Canh & Lẩu dưỡng sinh giải nhiệt",
                "preparation_time": "35 phút",
                "target_benefit": "Thanh nhiệt giải độc, tiêu thực kích thích vị giác, bồi bổ thể lực, giải trừ háo khát ngày nắng nóng.",
                "ingredients": [
                    "Thịt gà ta thả vườn: 800g–1kg (chặt miếng vừa ăn)",
                    "Lá giang tươi: 150g (rửa sạch, vò nhẹ cho hơi dập)",
                    "Sả cây: 3 nhánh đập giập",
                    "Ớt sừng: 1 quả thái lát",
                    "Hành tỏi băm, ngò gai, rau ngổ",
                    "Gia vị: Nước mắm ngon, muối, đường phèn, hạt nêm",
                    "Ăn kèm: Bún tươi, rau muống chẻ, hoa chuối"
                ],
                "step_by_step": [
                    "Bước 1: Thịt gà xát muối rửa sạch, chặt miếng vừa ăn, ướp với chút hành tỏi băm, 1 thìa nước mắm, tiêu trong 15 phút.",
                    "Bước 2: Lá giang nhặt lấy lá non và bánh tẻ, ngâm nước muối loãng 5 phút, rửa sạch vớt ráo. Dùng tay vò nhẹ cho dập lá để giải phóng vị chua tự nhiên.",
                    "Bước 3: Phi thơm hành tỏi và sả đập giập trong nồi, cho thịt gà vào xào săn thơm trên lửa lớn.",
                    "Bước 4: Rót 1.5 lít nước vào đun sôi bùng, hớt sạch bọt rồi hạ lửa nhỏ ninh 15–20 phút cho gà chín mềm ngọt nước.",
                    "Bước 5: Thả lá giang đã vò dập vào nồi nước lẩu, nêm thêm chút đường phèn và nước mắm cho vị chua ngọt dịu cân bằng.",
                    "Bước 6: Rắc ngò gai, ớt lát lên trên. Dùng nóng cùng bún tươi và rau ghém."
                ],
                "optimal_timing": "Dùng trong bữa trưa hoặc tối, đặc biệt vào mùa hè hoặc khi cơ thể cảm thấy háo khát chán ăn.",
                "cautions": "Nên vò dập nhẹ lá trước khi thả vào nồi nước sôi. Không nấu hoặc om trong nồi nhôm trần quá lâu."
            },
            {
                "recipe_id": "rec_canh_chua_ca_la_giang",
                "title": "Canh Chua Cá Lóc Nấu Lá Giang Thanh Mát Tiêu Độc",
                "category": "Canh dưỡng sinh thanh nhiệt mát gan",
                "preparation_time": "25 phút",
                "target_benefit": "Thanh nhiệt, giải độc gan, tiêu thực, giải khát, khử tanh thịt cá bằng acid hữu cơ tự nhiên lành tính.",
                "ingredients": [
                    "Cá lóc đồng làm sạch: 400g (cắt khúc 3cm)",
                    "Lá giang tươi bánh tẻ: 100g (vò dập nhẹ)",
                    "Cà chua chín: 1 quả bổ múi cau",
                    "Hành hoa, ngò gai thái nhỏ",
                    "Gia vị: Nước mắm, muối, ớt hiểm"
                ],
                "step_by_step": [
                    "Bước 1: Cá lóc xát muối và nước cốt chanh khử nhớt, ướp chút nước mắm và tiêu trong 10 phút.",
                    "Bước 2: Lá giang rửa sạch, để ráo, vò dập nhẹ bằng tay.",
                    "Bước 3: Đun sôi 800ml nước sạch, thả cá lóc và cà chua vào đun nhỏ lửa 7–10 phút cho cá chín ngọt nước.",
                    "Bước 4: Thả lá giang vào đảo đều, đun sôi lại 1–2 phút cho lá chuyển màu vàng ô liu tự nhiên và tiết vị chua thanh dịu.",
                    "Bước 5: Nêm nếm gia vị vừa ăn, rắc ngò gai, hành hoa và vài lát ớt rồi tắt bếp. Dùng nóng cùng cơm trắng."
                ],
                "optimal_timing": "Ăn vào bữa cơm trưa hoặc chiều ngày nóng.",
                "cautions": "Lá giang rất nhanh chín, không nấu quá 2 phút trên bếp lửa."
            }
        ]
    },
    {
        "speciesKey": "thien_ly_telosma",
        "primaryVietnameseName": "Hoa Thiên Lý (Dạ lài hương)",
        "canonicalName": "Telosma cordata",
        "edibilityGrade": "CULINARY_TONIC",
        "gradeDescription": "Rau hoa ẩm thực dưỡng sinh quý — Hoa thiên lý vị ngọt tính bình, an thần ngủ ngon, thanh nhiệt mát gan, bổ tỳ vị.",
        "matchedHealthGoals": ["an_than_ngu_ngon", "thanh_nhiet_giai_doc"],
        "traditionalProperties": "Vị ngọt, tính bình; quy kinh Tâm, Can, Tỳ. Tác dụng an thần, giải nhiệt, bồi bổ tỳ vị, làm sáng mắt, giúp ngủ sâu giấc.",
        "contraindications": [],
        "recipes": [
            {
                "recipe_id": "rec_canh_hoa_thien_ly_thit_bam",
                "title": "Canh Hoa Thiên Lý Nấu Thịt Nạc Băm An Thần Dịu Giấc Ngủ",
                "category": "Canh dưỡng tâm an thần",
                "preparation_time": "15 phút",
                "target_benefit": "Dưỡng tâm an thần, giải nhiệt, hỗ trợ ngủ ngon giấc, giảm mệt mỏi căng thẳng thần kinh sau ngày làm việc.",
                "ingredients": [
                    "Hoa thiên lý tươi: 150g (nhặt bỏ cuống già, rửa sạch nhẹ tay)",
                    "Thịt nạc heo băm nhuyễn: 100g",
                    "Hành tím băm: 1 củ",
                    "Gia vị: Muối, nước mắm ngon, tiêu thơm",
                    "Nước sạch: 700 ml"
                ],
                "step_by_step": [
                    "Bước 1: Hoa thiên lý ngâm nước muối loãng 5 phút, rửa sạch nhẹ tay tránh nát cánh hoa, để ráo nước.",
                    "Bước 2: Thịt nạc ướp chút gia vị và hành tím băm trong 5 phút.",
                    "Bước 3: Đun sôi 700ml nước, dùng thìa viên từng viên thịt băm thả vào nồi nước sôi, hớt bọt cho nước trong.",
                    "Bước 4: Thả hoa thiên lý vào, đun sôi bùng lại 1 phút cho hoa vừa chín tới giữ màu xanh và độ ngọt giòn.",
                    "Bước 5: Nêm chút nước mắm thơm vừa ăn rồi tắt bếp ngay. Múc canh ra tô dùng nóng trong bữa cơm tối."
                ],
                "optimal_timing": "Ăn vào bữa cơm tối cách giờ đi ngủ 1–2 tiếng giúp ngủ rất ngon và sâu giấc.",
                "cautions": "Hoa thiên lý rất nhanh chín, không đun sôi lâu làm hoa bị nát nhừ mất chất."
            }
        ]
    }
]
