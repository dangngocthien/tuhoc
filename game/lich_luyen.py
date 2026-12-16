"""Lịch Luyện: chọn vùng, bốc đối thủ, dấu hiệu mơ hồ, dò xét, rút lui. Thuần Python."""
import random

from game import combat

# lech: địch hơn/kém ta bao nhiêu tầng; hang: hạng quyết định tên và đồ rơi.
VUNG = {
    "ngoai_vi": {"ten": "Ngoại vi rừng trúc", "mo_ta": "Đường mòn quen thuộc, đa phần là kẻ yếu.",
                 "lech": (-3, 0), "hang": ("yeu", "ngang")},
    "tham_son": {"ten": "Thâm sơn", "mo_ta": "Rừng sâu sương dày, kẻ ngang tài, đôi khi hơn.",
                 "lech": (-1, 2), "hang": ("ngang", "manh")},
    "hiem_dia": {"ten": "Hiểm địa", "mo_ta": "Xương trắng đầy khe núi. Đồ tốt, mạng khó giữ.",
                 "lech": (1, 4), "hang": ("manh", "thu_linh")},
}
BAT_NGO = 0.08           # tỉ lệ gặp kẻ vượt xa vùng
LECH_BAT_NGO = (5, 8)
GAP_KE_THU = 0.15
LUA = 0.15               # tỉ lệ dấu hiệu sai sự thật
BI_PHAT_HIEN = 0.30      # dò xét bị phát hiện
RA_TAY_TRUOC = 1.15      # hệ số công của địch khi phát hiện ta dò xét

MUC = ("yeu", "ngang", "manh", "rat_manh")
DAU_HIEU = {
    "yeu": ["Khí tức hắn yếu ớt, bước chân loạn.", "Hắn thở dốc, tay cầm kiếm hơi run."],
    "ngang": ["Khí tức hắn trầm ổn, không lộ sơ hở.", "Hắn dừng bước, cũng đang đánh giá ngươi."],
    "manh": ["Sát khí ép tới, da ngươi hơi rát.", "Chim trong rừng im bặt khi hắn đến gần."],
    "rat_manh": ["Ngươi không nhìn thấu được người này.", "Linh lực trong người ngươi tự co rút lại."],
}


# Dáng sprite theo đuôi tên địch; không khớp nhóm nào là thú bốn chân.
DANG = (
    ("nguoi", ("Tặc", "Tu", "Chủ", "Pháp Sư", "Quỷ Tướng", "Tà Sĩ", "Ma Quân", "Ma Sứ", "Ma Tôn", "Đạo Tử",
               "Thiên Ma", "Đạo Tổ", "Tà Tiên", "Thiên Thi", "Hóa Thân")),
    ("chim", ("Điêu", "Nha Vương", "Độc Phong", "Ưng", "Điệp", "Phượng", "Bằng", "Kim Ô")),
    ("ran", ("Xà", "Ngạc", "Lằn", "Giao", "Giao Vương", "Tích", "Long", "Long Thạch Giáp", "Long Cổ Chủng", "Quy")),
    ("linh", ("Sơn Lâm", "Đằng Yêu", "Thụ Linh", "Tinh Linh", "Đằng Ma", "Thạch Linh", "Băng Phách", "Thôn Linh",
              "Thánh Linh", "Kiếm Linh")),
)


def sprite(ten, thu_muc):
    """Tên tệp trong static/hinh/khung_dau/. Chưa vẽ quai_<dáng>.png thì mượn sprite người."""
    dang = next((d for d, duoi in DANG if ten.endswith(duoi)), "thu")
    if dang != "nguoi" and (thu_muc / f"quai_{dang}.png").exists():
        return f"quai_{dang}.png"
    return f"doi_thu_{sum(map(ord, ten)) % 4 + 1}.png"


def boc(vung, level, toi_da, rng):
    """(tầng địch, hạng) cho một lần chạm mặt."""
    v = VUNG[vung]
    if rng.random() < BAT_NGO:
        lech, hang = rng.randint(*LECH_BAT_NGO), "thu_linh"
    else:
        lech = rng.randint(*v["lech"])
        hang = v["hang"][lech > sum(v["lech"]) / 2]
    return max(0, min(toi_da, level + lech)), hang


def dau_hieu(chenh, seed):
    r = random.Random(f"dau-hieu-{seed}")
    i = 0 if chenh <= -2 else 1 if chenh <= 1 else 2 if chenh <= 3 else 3
    if r.random() < LUA:
        i = r.choice([j for j in range(4) if abs(j - i) >= 2] or [j for j in range(4) if j != i])
    muc = MUC[i]
    ds = [x["text"] for x in combat.doc_noi_dung("dau_hieu") if x.get("muc") == muc and x.get("text")]
    return r.choice(ds or DAU_HIEU[muc])


def ti_le_thoat(chenh):
    return max(0.25, 0.9 - 0.15 * max(0, chenh))
