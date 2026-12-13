"""Chân truyền (5d-2): pháp bảo bản mệnh, Trấn Tông Chi Bảo mượn có hạn. Thuần Python.

Số liệu ở data/chi_so/the_gioi.json, khóa "chan_truyen" (không có khóa này = chưa mở).
"""


def he_so_ban_menh(cfg, canh_gioi):
    """Hệ số nhân chỉ số của bản mệnh; `canh_gioi` là thứ tự cảnh giới từ 0."""
    return 1 + cfg["ban_menh"]["he_so_moi_canh_gioi"] * canh_gioi


def buff_ban_menh(m, cfg, canh_gioi):
    """Chỉ số cộng thêm của bản mệnh: nhận chủ nên luôn hợp hệ, mạnh lên theo cảnh giới."""
    k = he_so_ban_menh(cfg, canh_gioi)
    return {c: v * k for c, v in m["buff"].items()}


def thang_con(thang_het, thang):
    """Số tháng tu luyện còn lại của món đang mượn (0 = hết hạn hoặc không mượn)."""
    return max(0, thang_het - thang)


def gop(*bo):
    """Cộng nhiều bộ chỉ số cộng thêm thành một."""
    tong = {}
    for b in bo:
        for k, v in b.items():
            tong[k] = tong.get(k, 0) + v
    return tong
