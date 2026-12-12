"""Bí cảnh: cổng xuất hiện ngẫu nhiên theo tháng tu luyện. Thuần Python.

Số liệu ở data/chi_so/bi_canh.json (để trống = chưa có cổng). Kịch bản chọn theo tên tệp:
bi_canh_thuong_<canh_gioi>_NN và bi_canh_lon_<canh_gioi>_NN (ví dụ luyen_khi).
"""
import unicodedata

from game import cau_hinh


def load():
    return cau_hinh.doc("bi_canh")


def ma_canh_gioi(ten):
    """'Luyện Khí' -> 'luyen_khi'."""
    s = unicodedata.normalize("NFD", ten.lower().replace("đ", "d"))
    return "".join(c for c in s if not unicodedata.combining(c)).replace(" ", "_")


def la_lon(ma):
    return ma.startswith("bi_canh_lon_")


def sinh(cfg, ds_ma, canh_gioi, thang_truoc, thang_sau, dang_mo, rng):
    """Mã các cổng mới sau khi tu luyện từ `thang_truoc` tới `thang_sau`. Mỗi chu kỳ đi qua được một lần thử."""
    moi = []
    for _ in range(thang_sau // cfg["chu_ky"] - thang_truoc // cfg["chu_ky"]):
        if len(dang_mo) + len(moi) >= cfg["toi_da_cong"] or rng.random() * 100 >= cfg["ti_le_xuat_hien"]:
            continue
        kha = [m for m in ds_ma if m.startswith("bi_canh_") and f"_{canh_gioi}_" in m
               and m not in dang_mo and m not in moi]
        if not kha:
            break
        lon = rng.random() * 100 < cfg["ti_le_lon"]
        moi.append(rng.choice([m for m in kha if la_lon(m) == lon] or kha))
    return moi
