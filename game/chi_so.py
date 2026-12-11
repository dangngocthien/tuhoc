"""Bảng chỉ số nhân vật: gốc theo cảnh giới, thiên về theo hệ, cộng buff công pháp."""
from game import cau_hinh


def load_stats():
    return cau_hinh.doc("chi_so_nhan_vat")


def bang_chi_so(stats, level, chi_so_canh_gioi, linh_can=None, cong_phap=None, phap_bao=None):
    """Trả về danh sách {"ma", "ten", "gia_tri", "don_vi", "tang_them"} (tang_them là % buff)."""
    thien_ve = {}
    if linh_can:
        for he in linh_can["he"]:
            for ma in stats["thien_ve_he"][he]:
                thien_ve[ma] = thien_ve.get(ma, 0) + stats["phan_tram_thien_ve"] / len(linh_can["he"])
    buff = cong_phap["buff"] if cong_phap else {}

    bang = []
    for cs in stats["chi_so"]:
        gia_tri = cs["goc"] * cs.get("nhan_moi_tang", 1) ** (level - 1)
        gia_tri += cs.get("cong_moi_canh_gioi", 0) * chi_so_canh_gioi
        tu_linh_can = thien_ve.get(cs["ma"], 0)
        tu_cong_phap = buff.get(cs["ma"], 0)
        tu_phap_bao = (phap_bao or {}).get(cs["ma"], 0)
        tang_them = tu_linh_can + tu_cong_phap + tu_phap_bao
        gia_tri *= 1 + tang_them / 100
        bang.append({"ma": cs["ma"], "ten": cs["ten"], "gia_tri": round(gia_tri, 1),
                     "don_vi": cs.get("don_vi", ""), "tang_them": round(tang_them, 1),
                     "tu_linh_can": round(tu_linh_can, 1), "tu_cong_phap": round(tu_cong_phap, 1),
                     "tu_phap_bao": round(tu_phap_bao, 1)})
    return bang
