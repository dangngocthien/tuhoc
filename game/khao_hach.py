"""Engine khảo hạch: chạy lần lượt các bước trong data/chi_so/tong_mon.json. Thuần Python.

Loại bước: do_bia (đủ tầng là qua), bien_co (chọn một hướng, có giá phải trả), loi_dai (đấu lần lượt).
"""


def giai(buoc, chon, level, linh_thach, dau):
    """Giải một bước. `dau(chenh_tang)` đánh một trận, trả về True nếu thắng.

    Trả về None nếu lựa chọn không hợp lệ hoặc không đủ linh thạch, ngược lại
    {"qua": bool, "mat_cong_hien": int, "mat_linh_thach": int, "so_thang": int}.
    """
    kq = {"qua": True, "mat_cong_hien": 0, "mat_linh_thach": 0, "so_thang": 0}
    if buoc["loai"] == "do_bia":
        kq["qua"] = level >= buoc["level"]
    elif buoc["loai"] == "loi_dai":
        for chenh in buoc["chenh_tang"]:
            if not dau(chenh):
                kq["qua"] = False
                break
            kq["so_thang"] += 1
    else:
        c = buoc["lua_chon"].get(chon)
        if c is None or linh_thach < c.get("mat_linh_thach", 0):
            return None
        kq["mat_cong_hien"] = c.get("mat_cong_hien", 0)
        kq["mat_linh_thach"] = c.get("mat_linh_thach", 0)
        if "tran_chenh_tang" in c:
            kq["qua"] = dau(c["tran_chenh_tang"])
    return kq
