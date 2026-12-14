"""Tông môn: chức vị, lượt, việc vặt, khảo hạch thăng chức. Thuần Python.

Số liệu ở data/chi_so/tong_mon.json (để trống = tông môn chưa mở, game vẫn chạy như cũ),
chữ ở data/noi_dung/tong_mon/chuong_1.json (để trống = dùng chữ mặc định trong code).
"""
import json

from game import cau_hinh

BAC = ("tap_dich", "ngoai_mon", "noi_mon", "chan_truyen", "thanh_tu")
TEN_BAC = {"tap_dich": "Tạp dịch", "ngoai_mon": "Ngoại môn", "noi_mon": "Nội môn",
           "chan_truyen": "Chân truyền", "thanh_tu": "Thánh tử"}
THU_MUC = cau_hinh.THU_MUC_NOI_DUNG / "tong_mon"


def load():
    """Số liệu tông môn, None nếu file còn trống. Sai định dạng thì ném LoiChiSo."""
    return cau_hinh.doc("tong_mon")


def load_noi_dung(thu_muc=THU_MUC):
    try:
        d = json.loads((thu_muc / "chuong_1.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


CHUONG_O = {2: "ngoai_mon", 3: "noi_mon", 4: "chan_truyen"}  # nơi NPC mỗi chương đứng (chương 1 theo vai, ở ban_do.py)


def chu(d, *khoa, mac_dinh=""):
    """Lấy chữ lồng nhiều cấp trong nội dung; thiếu hay sai kiểu thì trả về mặc định."""
    for k in khoa:
        d = d.get(k) if isinstance(d, dict) else None
    return d if isinstance(d, str) and d.strip() else mac_dinh


def load_npc(thu_muc=THU_MUC):
    """NPC chương 2 đến 4 (data/noi_dung/tong_mon/npc.json, danh sách); thiếu hay hỏng thì rỗng."""
    try:
        d = json.loads((thu_muc / "npc.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    return [x for x in d if isinstance(x, dict) and x.get("ten")] if isinstance(d, list) else []


HE = ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")
VU_KHI = ("kiem", "quyen", "song_dao", "con")


def load_dong_mon(thu_muc=THU_MUC):
    """Đệ tử đồng môn có tên (data/noi_dung/tong_mon/dong_mon.json, danh sách) cho Diễn Võ Trường và Đại Bỉ sau này.

    Thiếu, hỏng hay mục sai (thiếu ma/ten, hệ hay vũ khí lạ, level không phải số 1 đến 81) thì bỏ mục đó.
    """
    try:
        d = json.loads((thu_muc / "dong_mon.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    ok = lambda x: (isinstance(x, dict) and x.get("ma") and x.get("ten") and x.get("he") in HE and x.get("vu_khi") in VU_KHI
                    and isinstance(x.get("level"), int) and 1 <= x["level"] <= 81)
    return [x for x in d if ok(x)] if isinstance(d, list) else []


def _npc_theo_chuong(ds_ch1, noi_ch1, ds_moi):
    """[(chương, nơi đứng, NPC)] gộp NPC chương 1 (nơi theo vai) và NPC chương 2 đến 4 (nơi theo chương)."""
    ra = [(1, noi_ch1.get(x.get("vai")), x) for x in ds_ch1 if isinstance(x, dict) and x.get("ten")]
    return ra + [(x.get("chuong"), CHUONG_O.get(x.get("chuong")), x) for x in ds_moi]


def npc_hien(ma_noi, chuc_vi, ds_ch1, noi_ch1, ds_moi, dot_pha=None):
    """NPC đứng ở `ma_noi` mà người chơi đã gặp. Chương k hiện từ bậc thứ k; lời `gap_lan_dau` khi còn ở bậc đó, sau đó `sau_thang_chuc`.

    `dot_pha`: None nếu không vừa đột phá; nếu vừa đột phá thì là tập mã NPC đã nói lời đó rồi. NPC nào chưa nói (và có lời `sau_dot_pha`) thì nói lời ấy.
    Mỗi mục trả thêm `moc` và `the` (thẻ nhân vật, để API viết lời thoại).
    """
    cap = BAC.index(chuc_vi)
    ra = []
    for ch, noi, x in _npc_theo_chuong(ds_ch1, noi_ch1, ds_moi):
        if noi != ma_noi or cap < ch - 1:
            continue
        ma = chu(x, "ma")
        moc = "gap_lan_dau" if cap == ch - 1 else (
            "sau_dot_pha" if dot_pha is not None and ma not in dot_pha and chu(x, "loi", "sau_dot_pha") else "sau_thang_chuc")
        ra.append({"ma": ma, "ten": x["ten"], "chuc_danh": chu(x, "chuc_danh"), "loi": chu(x, "loi", moc), "moc": moc,
                   "the": {k: chu(x, k) for k in ("tinh_cach", "xung_ho", "cau_cua_mieng", "dieu_khong_noi")}})
    return ra


def npc_da_gap(chuc_vi, ds_ch1, noi_ch1, ds_moi):
    """Tập mã NPC đã xuất hiện với bậc hiện tại."""
    cap = BAC.index(chuc_vi)
    return {chu(x, "ma") for ch, noi, x in _npc_theo_chuong(ds_ch1, noi_ch1, ds_moi)
            if noi and isinstance(ch, int) and cap >= ch - 1 and chu(x, "ma")}


def phan_dien_chuong(ds_moi, chuong):
    """NPC phản diện của chương 2 đến 4, None nếu chưa có."""
    return next((x for x in ds_moi if x.get("chuong") == chuong and x.get("vai") == "phan_dien"), None)


def cong_luot(cfg, luot, thang_du, diem):
    """(lượt mới, số tháng lẻ) sau khi tu luyện thêm `diem` tháng."""
    them, thang_du = divmod(thang_du + diem, cfg["thang_moi_luot"])
    return min(cfg["luot_toi_da"], luot + them), thang_du


def phat_dan(bac, dan_du, diem):
    """(số đan được phát, số tháng lẻ) theo lịch phát của bậc."""
    if not bac["dan"]:
        return 0, dan_du
    return divmod(dan_du + diem, bac["dan"]["moi_thang"])


def bac_ke(chuc_vi):
    i = BAC.index(chuc_vi)
    return BAC[i + 1] if i + 1 < len(BAC) else None


def ky_sau(chu_ky, thang):
    return (thang // chu_ky + 1) * chu_ky


def mo_ky(cfg, chuc_vi, level, cong_hien, thang_truoc, thang_sau):
    """Mã bậc được thi nếu vừa qua một kỳ khảo hạch và đủ điều kiện, không thì None."""
    dich = bac_ke(chuc_vi)
    kh = cfg["khao_hach"].get(dich)
    if not kh or thang_sau // kh["chu_ky"] <= thang_truoc // kh["chu_ky"]:
        return None
    return dich if level >= kh["level"] and cong_hien >= kh["cong_hien"] else None
