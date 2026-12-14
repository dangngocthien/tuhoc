"""Hoạt động 5c-2: nhiệm vụ, Diễn Võ Trường, đổi cống hiến, địa điểm cấp Đại. Thuần Python.

Số liệu ở data/chi_so/the_gioi.json (để trống = chưa mở), chữ nhiệm vụ ở data/noi_dung/tong_mon/nhiem_vu.json
(để trống thì dùng chữ mặc định).
"""
import json
import random

from game import cau_hinh

TEP_NHIEM_VU = cau_hinh.THU_MUC_NOI_DUNG / "tong_mon" / "nhiem_vu.json"
MAC_DINH = {"ten": "Nhiệm vụ treo thưởng", "mo_ta": "", "thang": "", "thua": ""}


def load():
    return cau_hinh.doc("the_gioi")


def load_nhiem_vu(tep=TEP_NHIEM_VU):
    """Danh sách mẫu nhiệm vụ hợp lệ (mỗi mục cần 'ten'); thiếu hay hỏng thì rỗng."""
    try:
        ds = json.loads(tep.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    if not isinstance(ds, list):
        return []
    return [{k: str(x.get(k) or MAC_DINH[k]) for k in MAC_DINH} for x in ds if isinstance(x, dict) and x.get("ten")]


def chon_mau(ds_mau, khoa, so):
    """`so` mẫu cho bảng nhiệm vụ; cùng `khoa` thì ra cùng kết quả."""
    r = random.Random(khoa)
    if not ds_mau:
        return [MAC_DINH] * so
    ra = r.sample(ds_mau, min(so, len(ds_mau)))
    return [ra[i % len(ra)] for i in range(so)]


def chon_doi_thu(khoa, so, ten_ds, he_ds, so_sprite):
    """`so` đối thủ Diễn Võ Trường (tên, hệ, số sprite); cùng `khoa` thì ra cùng kết quả."""
    r = random.Random(khoa)
    return [{"ten": r.choice(ten_ds), "he": r.choice(he_ds), "sprite": r.randrange(so_sprite) + 1} for _ in range(so)]


SPRITE_VU_KHI = {"kiem": 1, "quyen": 2, "song_dao": 3, "con": 4}


def level_dong_mon(x, thang, tu_chat, max_level):
    """Tầng hiện tại của đồng môn: tầng gốc + tháng tu luyện / số tháng mỗi tầng của tư chất."""
    tc = (tu_chat or {}).get(x.get("tu_chat"))
    return min(max_level, x["level"] + (thang // tc["thang_moi_tang"] if tc else 0))


def chon_dong_mon(ds, level_ta, chenhs, thang, tu_chat, khoa, max_level):
    """Mỗi mức `chenh` một đồng môn khác nhau: bốc ngẫu nhiên (theo `khoa`) trong 3 người có tầng gần `level_ta + chenh` nhất.

    Trả về None nếu không đủ người; mỗi mục có thêm `level_hien` và `sprite`.
    """
    if len(ds) < len(chenhs):
        return None
    r, dung, ra = random.Random(khoa), set(), []
    for chenh in chenhs:
        dich = max(1, min(max_level, level_ta + chenh))
        con = sorted((x for x in ds if x["ma"] not in dung),
                     key=lambda x: (abs(level_dong_mon(x, thang, tu_chat, max_level) - dich), r.random()))[:3]
        x = r.choice(con)
        dung.add(x["ma"])
        ra.append({**x, "level_hien": level_dong_mon(x, thang, tu_chat, max_level), "sprite": SPRITE_VU_KHI[x["vu_khi"]]})
    return ra


def gia_doi(gia, he_so):
    """Giá cống hiến quy từ giá linh thạch."""
    return max(1, round(gia * he_so))


def cot_truyen_mo(ds, da_thang, da_xong, npc_da_gap):
    """Mã kịch bản cốt truyện đủ điều kiện và chưa xem. `ds` = the_gioi.json["cot_truyen"];
    `da_thang` = {tên địch: số lần thắng}; `npc_da_gap` = tập mã NPC đã xuất hiện."""
    tong = sum(da_thang.values())
    ra = []
    for ma, m in (ds or {}).items():
        if ma in da_xong:
            continue
        loai, gia_tri = m["loai"], m["gia_tri"]
        if (loai == "thang_nguoi" and da_thang.get(gia_tri, 0) > 0) or (loai == "thang_so" and tong >= gia_tri) \
                or (loai == "gap_npc" and gia_tri in npc_da_gap):
            ra.append(ma)
    return ra
