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


def chu(d, *khoa, mac_dinh=""):
    """Lấy chữ lồng nhiều cấp trong nội dung; thiếu hay sai kiểu thì trả về mặc định."""
    for k in khoa:
        d = d.get(k) if isinstance(d, dict) else None
    return d if isinstance(d, str) and d.strip() else mac_dinh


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
