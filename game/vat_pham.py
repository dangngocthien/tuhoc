"""Pháp bảo và phù lục. Chữ ở data/noi_dung/vat_pham/, số chỉnh ở đầu file này."""
import json

from game import cau_hinh
from game.cong_phap import CHI_SO, PHAM, VO_HE

THU_MUC = cau_hinh.THU_MUC_NOI_DUNG / "vat_pham"
BAC = list(PHAM)  # Phàm, Hoàng, Huyền, Địa

# ----- Số liệu (các danh sách 4 số xếp theo phẩm) -----
GIA = {"phap_bao": [40, 200, 700, 2000], "phu": [8, 30, 100, 300]}
KHONG_BAN = "Địa"
SO_O = {"phap_bao": 2, "phu": 1}
TI_LE_ROI = {"yeu": 10, "ngang": 20, "manh": 35, "thu_linh": 60}  # % theo hạng địch
ROI_PHAP_BAO = 30  # % món rơi ra là pháp bảo, còn lại là phù
KHAC_HE_CON = 0.5  # pháp bảo khác hệ linh căn còn một nửa chỉ số
PHAN_TRAM = {
    "tang": [10, 18, 28, 40], "loi_kich": [8, 12, 18, 25], "ho_thuan": [10, 18, 28, 40],
    "hoi_xuan": [15, 22, 30, 40], "phan_chan": [8, 12, 18, 25], "pha_khac": [30, 50, 70, 100],
    "don_than": [40, 60, 80, 100], "tu_bao": [25, 50, 75, 100],
}
TANG = {"tang_cong": "cong", "tang_thu": "thu", "tang_khi_huyet": "khi_huyet", "tang_toc": "toc_danh",
        "tang_ne": "ne", "tang_chi_mang": "ti_le_chi_mang", "tang_st_chi_mang": "st_chi_mang"}


def _hop_le(m, kieu):
    try:
        if not (0 < len(m["ma"]) <= 60 and m["ten"] and m["pham"] in BAC):
            return False
        if kieu == "phu":
            return m["loai"] in TANG or m["loai"] in PHAN_TRAM
        return bool(m["he"]) and set(m["buff"]) <= CHI_SO and all(v > 0 for v in m["buff"].values())
    except (KeyError, TypeError, AttributeError):
        return False


def load(thu_muc=THU_MUC):
    """Trả về (dict mã -> vật phẩm, số mục lỗi). Mục lỗi bị bỏ qua."""
    ds, loi = {}, 0
    for kieu in SO_O:
        try:
            muc = json.loads((thu_muc / f"{kieu}.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            loi += 1
            continue
        for m in muc if isinstance(muc, list) else []:
            if _hop_le(m, kieu) and m["ma"] not in ds:
                ds[m["ma"]] = {**m, "kieu": kieu, "gia": GIA[kieu][BAC.index(m["pham"])]}
            else:
                loi += 1
    return ds, loi


def buff_phap_bao(deo, linh_can):
    """Tổng % cộng chỉ số của các pháp bảo đang đeo."""
    tong = {}
    for m in deo:
        hop = m["he"] == VO_HE or bool(linh_can and m["he"] in linh_can["he"])
        for k, v in m["buff"].items():
            tong[k] = tong.get(k, 0) + v * (1 if hop else KHAC_HE_CON)
    return tong


def phan_tram(phu):
    loai = "tang" if phu["loai"] in TANG else phu["loai"]
    return PHAN_TRAM[loai][BAC.index(phu["pham"])]


def ap_phu(ta, phu):
    """Bản sao chỉ số của ta sau khi dùng phù."""
    ta = dict(ta)
    if phu:
        if phu["loai"] in TANG:
            ta[TANG[phu["loai"]]] *= 1 + phan_tram(phu) / 100
        else:
            ta[phu["loai"]] = phan_tram(phu)
    return ta


def roi(ds, hang, canh_gioi, rng):
    """Vật phẩm rơi sau trận thắng hoặc None. Phẩm theo cảnh giới của địch."""
    if rng.random() * 100 >= TI_LE_ROI[hang]:
        return None
    pham = BAC[min(canh_gioi, len(BAC) - 1)]
    kieu = "phap_bao" if rng.random() * 100 < ROI_PHAP_BAO else "phu"
    ung = [m for m in ds.values() if m["pham"] == pham and m["kieu"] == kieu]
    return rng.choice(ung) if ung else None
