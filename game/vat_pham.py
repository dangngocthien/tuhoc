"""Pháp bảo và phù lục. Chữ ở data/noi_dung/vat_pham/, số ở data/chi_so/vat_pham.json."""
import json

from game import cau_hinh
from game.cong_phap import CHI_SO, PHAM, VO_HE

THU_MUC = cau_hinh.THU_MUC_NOI_DUNG / "vat_pham"
BAC = list(PHAM)  # Phàm, Hoàng, Huyền, Địa

# Số liệu: data/chi_so/vat_pham.json
VP = cau_hinh.doc("vat_pham")
GIA, KHONG_BAN, SO_O = VP["gia"], VP["pham_khong_ban"], VP["so_o"]
TI_LE_ROI, ROI_PHAP_BAO = VP["ti_le_roi_phan_tram"], VP["roi_ra_phap_bao_phan_tram"]
KHAC_HE_CON, PHAN_TRAM = VP["khac_he_con"], VP["phu_phan_tram"]
TANG = {"tang_cong": "cong", "tang_thu": "thu", "tang_khi_huyet": "khi_huyet", "tang_toc": "toc_danh",
        "tang_ne": "ne", "tang_chi_mang": "ti_le_chi_mang", "tang_st_chi_mang": "st_chi_mang"}
TEN_CHI_SO = {c["ma"]: c["ten"] for c in cau_hinh.doc("chi_so_nhan_vat")["chi_so"]}
# Phù không tăng chỉ số mà có tác dụng riêng: câu mô tả, {} là sức của phù (số trong vat_pham.json).
MO_TA_HIEU_UNG = {
    "loi_kich": "Đầu trận gây sát thương bằng {}% khí huyết đối thủ",
    "ho_thuan": "Khiên hấp thu sát thương bằng {}% khí huyết",
    "hoi_xuan": "Khi khí huyết nguy cấp, hồi {}% khí huyết (một lần)",
    "phan_chan": "Phản lại {}% sát thương nhận vào",
    "pha_khac": "Giảm {}% bất lợi khi bị đối thủ khắc hệ",
    "don_than": "Thua trận thì giảm {}% thời gian dưỡng thương",
    "tu_bao": "Thắng trận thì thêm {}% linh thạch",
}
CONG_THANG = {"tang_ne", "tang_chi_mang", "tang_st_chi_mang"}  # cộng thẳng điểm %, không nhân (chỉ số gốc nhỏ nên nhân gần như vô nghĩa)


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
                if kieu == "phu":
                    ds[m["ma"]]["hieu_ung"] = hieu_ung(m)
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


def hieu_ung(phu):
    """Dòng chữ nói phù làm gì, cùng kiểu với dòng chỉ số cộng thêm của công pháp: 'Né +40%'."""
    so = phan_tram(phu)
    if phu["loai"] in TANG:
        return f"{TEN_CHI_SO[TANG[phu['loai']]]} +{so}%"
    return MO_TA_HIEU_UNG.get(phu["loai"], "").format(so)


def ap_phu(ta, phu):
    """Bản sao chỉ số của ta sau khi dùng phù."""
    ta = dict(ta)
    if phu:
        if phu["loai"] in CONG_THANG:
            ta[TANG[phu["loai"]]] += phan_tram(phu)
        elif phu["loai"] in TANG:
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
