"""Đọc và kiểm tra mọi file chỉ số trong data/chi_so/. Thuần Python.

Mọi con số chỉnh được của game nằm ở data/chi_so/ (xem README.md ở đó). Sai định dạng thì
`doc()` báo rõ file nào, chỗ nào, thay vì để game chạy sai âm thầm.
"""
import json
import re
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent / "data"
THU_MUC_CHI_SO = GOC / "chi_so"
THU_MUC_NOI_DUNG = GOC / "noi_dung"
THU_TU_CAP = ("tieu", "trung", "dai", "thien")  # cơ duyên từ thấp lên cao, phải đúng thứ tự trong su_kien.json


class LoiChiSo(Exception):
    """File chỉ số sai hoặc thiếu."""


def _la_so(x, lo=None, hi=None, nguyen=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or (nguyen and not isinstance(x, int)):
        return False
    return (lo is None or x >= lo) and (hi is None or x <= hi)


def _so(loi, duong, x, lo=None, hi=None, nguyen=False):
    if not _la_so(x, lo, hi, nguyen):
        gioi_han = (f" từ {lo}" if lo is not None else "") + (f" đến {hi}" if hi is not None else "")
        loi.append(f"{duong}: {x!r} không hợp lệ (cần số{' nguyên' if nguyen else ''}{gioi_han})")


def _doan(loi, duong, x, nguyen=False):
    if not (isinstance(x, list) and len(x) == 2 and all(_la_so(v, 0, nguyen=nguyen) for v in x) and x[0] <= x[1]):
        loi.append(f"{duong}: cần dạng [nhỏ, lớn] gồm hai số không âm, nhỏ ≤ lớn; đang là {x!r}")


def _dt(loi, duong, x, khoa):
    """True nếu x là đối tượng có đủ các khóa."""
    if not isinstance(x, dict):
        loi.append(f"{duong}: phải là đối tượng {{...}}")
        return False
    thieu = [k for k in khoa if k not in x]
    if thieu:
        loi.append(f"{duong}: thiếu {', '.join(thieu)}")
    return not thieu


def _chuoi(loi, duong, x):
    if not isinstance(x, str) or not x.strip():
        loi.append(f"{duong}: cần là chữ không rỗng")


def _ds(loi, duong, x):
    if not isinstance(x, list) or not x:
        loi.append(f"{duong}: phải là danh sách không rỗng")
        return False
    return True


# ---------- Kiểm tra từng file ----------

def _loi_tu_luyen(d):
    loi = []
    if _dt(loi, "tu_luyen", d, ("linh_luc_moi_do_kho", "he_so_tieu_canh")):
        _so(loi, "linh_luc_moi_do_kho", d["linh_luc_moi_do_kho"], 1, nguyen=True)
        _so(loi, "he_so_tieu_canh", d["he_so_tieu_canh"], 0.01)
    return loi


def _loi_canh_gioi(d):
    loi = []
    if _ds(loi, "canh_gioi", d):
        for i, r in enumerate(d, 1):
            if _dt(loi, f"cảnh giới {i}", r, ("name", "tang", "diem", "he_so_chuan")):
                _chuoi(loi, f"cảnh giới {i}: name", r["name"])
                _so(loi, f"cảnh giới {i}: tang", r["tang"], 1, nguyen=True)
                _so(loi, f"cảnh giới {i}: diem", r["diem"], 1)
                _so(loi, f"cảnh giới {i}: he_so_chuan", r["he_so_chuan"], 0.01)
        ten = [r.get("name") for r in d if isinstance(r, dict)]
        loi += [f"trùng tên cảnh giới: {t}" for t in sorted({t for t in ten if ten.count(t) > 1}, key=str)]
    return loi


def _loi_linh_can(d):
    loi = []
    if not _dt(loi, "linh_can", d, ("gia_quay", "ngu_hanh", "bien_di", "bac")):
        return loi
    _so(loi, "gia_quay", d["gia_quay"], 0, nguyen=True)
    for nhom in ("ngu_hanh", "bien_di"):
        if _ds(loi, nhom, d[nhom]) and not all(isinstance(x, str) for x in d[nhom]):
            loi.append(f"{nhom}: mỗi phần tử phải là chữ")
    if _ds(loi, "bac", d["bac"]):
        tong = 0
        for i, b in enumerate(d["bac"], 1):
            if not _dt(loi, f"bậc {i}", b, ("sao", "ten", "ti_le", "he_so", "nhom", "so_he")):
                continue
            _so(loi, f"bậc {i}: ti_le", b["ti_le"], 0.0001)
            _so(loi, f"bậc {i}: he_so", b["he_so"], 0.01)
            _so(loi, f"bậc {i}: sao", b["sao"], 1, nguyen=True)
            if b["nhom"] not in ("ngu_hanh", "bien_di"):
                loi.append(f"bậc {i}: nhom phải là ngu_hanh hoặc bien_di")
            elif isinstance(d[b["nhom"]], list):
                _so(loi, f"bậc {i}: so_he", b["so_he"], 1, len(d[b["nhom"]]), nguyen=True)
            tong += b["ti_le"] if _la_so(b["ti_le"]) else 0
        if abs(tong - 100) > 0.01:
            loi.append(f"ti_le của các bậc cộng lại là {tong}, phải bằng 100")
    return loi


def _loi_chi_so_nhan_vat(d):
    loi = []
    if not _dt(loi, "chi_so_nhan_vat", d, ("chi_so", "thien_ve_he", "phan_tram_thien_ve")):
        return loi
    _so(loi, "phan_tram_thien_ve", d["phan_tram_thien_ve"], 0)
    ma = set()
    if _ds(loi, "chi_so", d["chi_so"]):
        for i, c in enumerate(d["chi_so"], 1):
            if _dt(loi, f"chỉ số {i}", c, ("ma", "ten", "goc")):
                ma.add(c["ma"])
                _so(loi, f"chỉ số {i}: goc", c["goc"], 0)
    if not isinstance(d["thien_ve_he"], dict):
        loi.append("thien_ve_he: phải là đối tượng {...}")
    else:
        for he, ds in d["thien_ve_he"].items():
            if not isinstance(ds, list) or not set(ds) <= ma:
                loi.append(f"thien_ve_he[{he}]: phải là danh sách mã chỉ số có trong 'chi_so'")
    return loi


def _loi_cong_phap(d):
    loi = []
    if _dt(loi, "cong_phap", d, ("pham",)) and isinstance(d["pham"], dict) and d["pham"]:
        for ten, p in d["pham"].items():
            if _dt(loi, f"phẩm {ten}", p, ("canh_gioi", "gia", "tu_luyen", "chien_dau", "vo")):
                _chuoi(loi, f"phẩm {ten}: canh_gioi", p["canh_gioi"])
                for k in ("gia", "tu_luyen", "chien_dau", "vo"):
                    _so(loi, f"phẩm {ten}: {k}", p[k], 0.0001)
    elif not loi:
        loi.append("pham: phải là đối tượng không rỗng")
    return loi


def _loi_su_kien(d):
    loi = []
    if not _dt(loi, "su_kien", d, ("thang_moi_su_kien", "co_duyen_phan_tram", "thuong", "can_than", "cap")):
        return loi
    _so(loi, "thang_moi_su_kien", d["thang_moi_su_kien"], 1, nguyen=True)
    _so(loi, "co_duyen_phan_tram", d["co_duyen_phan_tram"], 0, 100)
    if _dt(loi, "thuong", d["thuong"], ("tu_vi_phan_tram", "linh_thach", "mat_linh_thach")):
        _so(loi, "thuong.tu_vi_phan_tram", d["thuong"]["tu_vi_phan_tram"], 0)
        _doan(loi, "thuong.linh_thach", d["thuong"]["linh_thach"], True)
        _doan(loi, "thuong.mat_linh_thach", d["thuong"]["mat_linh_thach"], True)
    if _dt(loi, "can_than", d["can_than"], ("de_hon_phan_tram", "thuong_phan_tram", "lay_toi_da_phan_tram")):
        _so(loi, "can_than.de_hon_phan_tram", d["can_than"]["de_hon_phan_tram"], 0, 100)
        _so(loi, "can_than.thuong_phan_tram", d["can_than"]["thuong_phan_tram"], 0, 100)
        _so(loi, "can_than.lay_toi_da_phan_tram", d["can_than"]["lay_toi_da_phan_tram"], 1, 100)
    cap = d["cap"]
    if not isinstance(cap, dict) or tuple(cap) != THU_TU_CAP:
        loi.append(f"cap: phải có đúng các cấp {', '.join(THU_TU_CAP)} theo thứ tự thấp đến cao")
        return loi
    for ma, c in cap.items():
        khoa = ("ten", "ti_le_roi_phan_tram", "ti_le_lay_phan_tram", "linh_thach", "tu_vi_phan_tram",
                "phat_linh_thach", "phat_tu_vi_phan_tram", "bien_mat")
        if not _dt(loi, f"cap.{ma}", c, khoa):
            continue
        _chuoi(loi, f"cap.{ma}.ten", c["ten"])
        _so(loi, f"cap.{ma}.ti_le_roi_phan_tram", c["ti_le_roi_phan_tram"], 0, 100)
        _so(loi, f"cap.{ma}.ti_le_lay_phan_tram", c["ti_le_lay_phan_tram"], 0, 100)
        _doan(loi, f"cap.{ma}.linh_thach", c["linh_thach"], True)
        _so(loi, f"cap.{ma}.tu_vi_phan_tram", c["tu_vi_phan_tram"], 0)
        if c["phat_linh_thach"] is not None:
            _doan(loi, f"cap.{ma}.phat_linh_thach", c["phat_linh_thach"], True)
        _so(loi, f"cap.{ma}.phat_tu_vi_phan_tram", c["phat_tu_vi_phan_tram"], 0, 100)
        if not isinstance(c["bien_mat"], bool):
            loi.append(f"cap.{ma}.bien_mat: phải là true hoặc false")
    tong = sum(c["ti_le_roi_phan_tram"] for c in cap.values() if isinstance(c, dict) and _la_so(c.get("ti_le_roi_phan_tram")))
    if abs(tong - 100) > 0.01:
        loi.append(f"ti_le_roi_phan_tram của các cấp cộng lại là {tong}, phải bằng 100")
    return loi


def _loi_dot_pha(d):
    loi = []
    if _dt(loi, "dot_pha", d, ("ti_le_phan_tram", "bao_hiem_phan_tram", "mat_khi_truot_phan_tram")):
        if _ds(loi, "ti_le_phan_tram", d["ti_le_phan_tram"]):
            for i, x in enumerate(d["ti_le_phan_tram"], 1):
                _so(loi, f"ti_le_phan_tram[{i}]", x, 0, 100)
        _so(loi, "bao_hiem_phan_tram", d["bao_hiem_phan_tram"], 0, 100)
        _so(loi, "mat_khi_truot_phan_tram", d["mat_khi_truot_phan_tram"], 0, 100)
    return loi


def _loi_loi_ke_api(d):
    loi = []
    khoa = ("bat", "model", "thoi_gian_cho_giay", "so_tu_toi_da", "token_toi_da", "muc_suy_nghi", "dot_pha", "co_duyen",
            "loi_thoai", "loi_thoai_tran_ngay", "loi_thoai_so_cau_nho")
    if not _dt(loi, "loi_ke_api", d, khoa):
        return loi
    for k in ("bat", "dot_pha", "loi_thoai"):
        if not isinstance(d[k], bool):
            loi.append(f"{k}: phải là true hoặc false")
    if not isinstance(d["model"], str) or not re.fullmatch(r"[A-Za-z0-9._-]+", d["model"]):
        loi.append("model: cần là tên model, chỉ gồm chữ, số, dấu chấm, gạch ngang, gạch dưới")
    _so(loi, "thoi_gian_cho_giay", d["thoi_gian_cho_giay"], 1, 60)
    _so(loi, "so_tu_toi_da", d["so_tu_toi_da"], 10, nguyen=True)
    _so(loi, "token_toi_da", d["token_toi_da"], 64, nguyen=True)
    _so(loi, "loi_thoai_tran_ngay", d["loi_thoai_tran_ngay"], 0, nguyen=True)
    _so(loi, "loi_thoai_so_cau_nho", d["loi_thoai_so_cau_nho"], 0, 10, nguyen=True)
    if not isinstance(d["muc_suy_nghi"], str):
        loi.append("muc_suy_nghi: phải là chữ (để rỗng nếu model không nhận)")
    if not isinstance(d["co_duyen"], list) or not set(d["co_duyen"]) <= set(THU_TU_CAP):
        loi.append(f"co_duyen: phải là danh sách gồm các cấp trong {', '.join(THU_TU_CAP)} (có thể rỗng)")
    return loi


def _loi_chien_dau(d):
    loi = []
    so = ("thang_moi_luot", "luot_toi_da", "don_toi_da", "so_tran_mo_phong")
    he = ("he_so_sat_thuong", "khac", "bi_khac", "bien_di")
    if _dt(loi, "chien_dau", d, so + he + ("phong_do_phan_tram", "hang", "phong_do_dich", "suc_manh_toi_da",
                                           "at_chu_bai_phan_tram", "at_chu_bai_he_so", "linh_can_dich",
                                           "thang_moi_tang_ke_thu", "ke_thu_toi_da", "linh_thach_moi_tang", "duong_thuong")):
        for k in so + ("thang_moi_tang_ke_thu", "ke_thu_toi_da"):
            _so(loi, k, d[k], 1, nguyen=True)
        for k in he + ("suc_manh_toi_da", "at_chu_bai_he_so"):
            _so(loi, k, d[k], 0.01)
        _so(loi, "phong_do_phan_tram", d["phong_do_phan_tram"], 0, 99)
        _so(loi, "at_chu_bai_phan_tram", d["at_chu_bai_phan_tram"], 0, 100)
        _doan(loi, "phong_do_dich", d["phong_do_dich"])
        _doan(loi, "linh_thach_moi_tang", d["linh_thach_moi_tang"], True)
        _ds(loi, "hang", d["hang"])
        dt = d["duong_thuong"]
        if _dt(loi, "duong_thuong", dt, ("co_ban", "moi_tang_manh_hon", "moi_tang_yeu_hon", "toi_thieu", "toi_da")):
            for k in ("moi_tang_manh_hon", "moi_tang_yeu_hon"):
                _so(loi, f"duong_thuong.{k}", dt[k], 0)
            for k in ("toi_thieu", "co_ban", "toi_da"):
                _so(loi, f"duong_thuong.{k}", dt[k], 1, nguyen=True)
            if all(_la_so(dt[k], 1, nguyen=True) for k in ("toi_thieu", "co_ban", "toi_da")) \
                    and not dt["toi_thieu"] <= dt["co_ban"] <= dt["toi_da"]:
                loi.append("duong_thuong: cần toi_thieu ≤ co_ban ≤ toi_da")
        if _ds(loi, "linh_can_dich", d["linh_can_dich"]):
            for c in d["linh_can_dich"]:
                if _dt(loi, "linh_can_dich", c, ("he_so", "tang_toi_da")):
                    _so(loi, "linh_can_dich.he_so", c["he_so"], 0.01)
                    _so(loi, "linh_can_dich.tang_toi_da", c["tang_toi_da"], 0, nguyen=True)
    return loi


def _loi_vat_pham(d):
    loi = []
    khoa = ("gia", "pham_khong_ban", "pham_roi_toi_da", "so_o", "ti_le_roi_phan_tram", "roi_ra_phap_bao_phan_tram",
            "roi_ra_dan_phan_tram", "roi_ra_tran_phap_phan_tram", "khac_he_con", "phu_phan_tram",
            "tran_phap", "dan_giam_thang")
    if not _dt(loi, "vat_pham", d, khoa):
        return loi

    def bon_so(ten, ds, duoi, tren=None, nguyen=False):
        if not isinstance(ds, list) or len(ds) != 4:
            loi.append(f"{ten}: phải có đúng 4 số (Phàm, Hoàng, Huyền, Địa)")
            return
        for i, x in enumerate(ds, 1):
            _so(loi, f"{ten}[{i}]", x, duoi, tren, nguyen)

    if _dt(loi, "gia", d["gia"], ("phap_bao", "phu", "tran_phap", "dan_duoc")):
        for k in ("phap_bao", "phu", "tran_phap", "dan_duoc"):
            bon_so(f"gia.{k}", d["gia"][k], 1)
    if _dt(loi, "tran_phap", d["tran_phap"], ("thang", "phan_tram", "vo_he_so")):
        bon_so("tran_phap.thang", d["tran_phap"]["thang"], 1, nguyen=True)
        bon_so("tran_phap.phan_tram", d["tran_phap"]["phan_tram"], 0)
        _so(loi, "tran_phap.vo_he_so", d["tran_phap"]["vo_he_so"], 0, 1)
    bon_so("dan_giam_thang", d["dan_giam_thang"], 1, nguyen=True)
    if _dt(loi, "so_o", d["so_o"], ("phap_bao", "phu")):
        _so(loi, "so_o.phap_bao", d["so_o"]["phap_bao"], 1, nguyen=True)
        _so(loi, "so_o.phu", d["so_o"]["phu"], 1, 1, nguyen=True)  # chiến đấu chỉ dùng được 1 phù
    hang = ("yeu", "ngang", "manh", "thu_linh")
    if _dt(loi, "ti_le_roi_phan_tram", d["ti_le_roi_phan_tram"], hang):
        for k in hang:
            _so(loi, f"ti_le_roi_phan_tram.{k}", d["ti_le_roi_phan_tram"][k], 0, 100)
    roi = ("roi_ra_phap_bao_phan_tram", "roi_ra_dan_phan_tram", "roi_ra_tran_phap_phan_tram")
    for k in roi:
        _so(loi, k, d[k], 0, 100)
    if all(_la_so(d[k], 0, 100) for k in roi) and sum(d[k] for k in roi) > 100:
        loi.append("roi_ra_*_phan_tram: tổng pháp bảo + đan + trận pháp không được quá 100 (phần còn lại là phù)")
    _so(loi, "khac_he_con", d["khac_he_con"], 0, 1)
    if d["pham_khong_ban"] not in ("Phàm", "Hoàng", "Huyền", "Địa"):
        loi.append("pham_khong_ban: phải là Phàm, Hoàng, Huyền hoặc Địa")
    if d["pham_roi_toi_da"] not in ("Phàm", "Hoàng", "Huyền", "Địa"):
        loi.append("pham_roi_toi_da: phải là Phàm, Hoàng, Huyền hoặc Địa")
    loai = ("tang", "loi_kich", "ho_thuan", "hoi_xuan", "phan_chan", "pha_khac", "don_than", "tu_bao")
    if _dt(loi, "phu_phan_tram", d["phu_phan_tram"], loai):
        for k in loai:
            tren = 100 if k in ("pha_khac", "don_than") else None
            bon_so(f"phu_phan_tram.{k}", d["phu_phan_tram"][k], 0, tren)
    return loi


def _loi_tong_mon(d):
    loi = []
    if not _dt(loi, "tong_mon", d, ("thang_moi_luot", "luot_toi_da", "viec_vat", "thu_mua_phan_tram", "bac", "khao_hach")):
        return loi
    _so(loi, "thang_moi_luot", d["thang_moi_luot"], 1, nguyen=True)
    _so(loi, "luot_toi_da", d["luot_toi_da"], 1, nguyen=True)
    _so(loi, "thu_mua_phan_tram", d["thu_mua_phan_tram"], 0, 100)
    if _dt(loi, "viec_vat", d["viec_vat"], ("cong_hien",)):
        _doan(loi, "viec_vat.cong_hien", d["viec_vat"]["cong_hien"], True)
    if _dt(loi, "bac", d["bac"], ("tap_dich", "ngoai_mon")):
        for ma, b in d["bac"].items():
            if not _dt(loi, f"bac.{ma}", b, ("linh_khi", "luong", "dan", "pham_ban")):
                continue
            _so(loi, f"bac.{ma}.linh_khi", b["linh_khi"], 0.01)
            _so(loi, f"bac.{ma}.luong", b["luong"], 0, nguyen=True)
            if b["pham_ban"] not in ("Phàm", "Hoàng", "Huyền"):
                loi.append(f"bac.{ma}.pham_ban: phải là Phàm, Hoàng hoặc Huyền")
            if b["dan"] is not None and _dt(loi, f"bac.{ma}.dan", b["dan"], ("ma", "moi_thang")):
                _chuoi(loi, f"bac.{ma}.dan.ma", b["dan"]["ma"])
                _so(loi, f"bac.{ma}.dan.moi_thang", b["dan"]["moi_thang"], 1, nguyen=True)
    if not _dt(loi, "khao_hach", d["khao_hach"], ("ngoai_mon",)):
        return loi
    for ma in d["khao_hach"]:
        if ma not in d["bac"]:
            loi.append(f"khao_hach.{ma}: thiếu bac.{ma}, thăng chức xong sẽ không có lương và nơi ở")
    for ma, k in d["khao_hach"].items():
        ten = f"khao_hach.{ma}"
        if not _dt(loi, ten, k, ("chu_ky", "level", "cong_hien")):
            continue
        _so(loi, f"{ten}.chu_ky", k["chu_ky"], 1, nguyen=True)
        _so(loi, f"{ten}.level", k["level"], 1, nguyen=True)
        _so(loi, f"{ten}.cong_hien", k["cong_hien"], 0, nguyen=True)
        if "kich_ban" in k:  # khảo hạch chạy bằng engine kịch bản, không có "buoc"
            _chuoi(loi, f"{ten}.kich_ban", k["kich_ban"])
            continue
        if not _ds(loi, f"{ten}.buoc", k.get("buoc")):
            continue
        for i, b in enumerate(k["buoc"], 1):
            tb = f"{ten}.buoc[{i}]"
            if not _dt(loi, tb, b, ("ma", "loai")):
                continue
            _chuoi(loi, f"{tb}.ma", b["ma"])
            if b["loai"] == "do_bia":
                _so(loi, f"{tb}.level", b.get("level"), 1, nguyen=True)
            elif b["loai"] == "loi_dai":
                if _ds(loi, f"{tb}.chenh_tang", b.get("chenh_tang")):
                    for x in b["chenh_tang"]:
                        _so(loi, f"{tb}.chenh_tang", x, -8, 8, nguyen=True)
            elif b["loai"] == "bien_co":
                lc = b.get("lua_chon")
                if not isinstance(lc, dict) or not lc or not all(isinstance(c, dict) for c in lc.values()):
                    loi.append(f"{tb}.lua_chon: phải là đối tượng không rỗng, mỗi lựa chọn là một đối tượng")
                    continue
                for m, c in lc.items():
                    for khoa, x in c.items():
                        if khoa in ("mat_cong_hien", "mat_linh_thach"):
                            _so(loi, f"{tb}.{m}.{khoa}", x, 0, nguyen=True)
                        elif khoa == "tran_chenh_tang":
                            _so(loi, f"{tb}.{m}.{khoa}", x, -8, 8, nguyen=True)
                        else:
                            loi.append(f"{tb}.{m}: khóa lạ '{khoa}'")
                if not any("mat_linh_thach" not in c for c in lc.values()):
                    loi.append(f"{tb}: phải có ít nhất một lựa chọn không tốn linh thạch")
            else:
                loi.append(f"{tb}.loai: phải là do_bia, bien_co hoặc loi_dai")
    return loi


def _loi_bi_canh(d):
    loi = []
    khoa = ("chu_ky", "ti_le_xuat_hien", "ti_le_lon", "ton_tai", "toi_da_cong")
    if _dt(loi, "bi_canh", d, khoa):
        for k in ("chu_ky", "ton_tai", "toi_da_cong"):
            _so(loi, k, d[k], 1, nguyen=True)
        for k in ("ti_le_xuat_hien", "ti_le_lon"):
            _so(loi, k, d[k], 0, 100)
    return loi


def _loi_dai_bi(d):
    loi = []
    khoa = ("chu_ky", "so_nguoi", "tu_chat", "npc", "vo_danh", "tran_npc", "thuong")
    if not _dt(loi, "dai_bi", d, khoa):
        return loi
    _so(loi, "chu_ky", d["chu_ky"], 1, nguyen=True)
    n = d["so_nguoi"]
    _so(loi, "so_nguoi", n, 4, 64, nguyen=True)
    if _la_so(n, 4, 64, True) and n & (n - 1):
        loi.append(f"so_nguoi: {n!r} phải là lũy thừa của 2 (4, 8, 16, 32, 64)")
    tc = d["tu_chat"]
    if isinstance(tc, dict) and tc:
        for ten, x in tc.items():
            if _dt(loi, f"tu_chat.{ten}", x, ("thang_moi_tang", "dao_dong")):
                _so(loi, f"tu_chat.{ten}.thang_moi_tang", x["thang_moi_tang"], 1, nguyen=True)
                _so(loi, f"tu_chat.{ten}.dao_dong", x["dao_dong"], 0, nguyen=True)
    else:
        loi.append("tu_chat: phải là đối tượng không rỗng {tên tư chất: {...}}")
        tc = {}
    if not isinstance(d["npc"], dict):
        loi.append("npc: phải là đối tượng {mã NPC: {level, tu_chat}}")
    else:
        if _la_so(n, 4, 64, True) and len(d["npc"]) > n - 1:
            loi.append(f"npc: có {len(d['npc'])} người, nhiều hơn so_nguoi - 1 = {n - 1} chỗ")
        for ma, x in d["npc"].items():
            if _dt(loi, f"npc.{ma}", x, ("level", "tu_chat")):
                _so(loi, f"npc.{ma}.level", x["level"], 1, nguyen=True)
                if x["tu_chat"] not in tc:
                    loi.append(f"npc.{ma}.tu_chat: '{x['tu_chat']}' không có trong tu_chat")
    if _dt(loi, "vo_danh", d["vo_danh"], ("lech",)):
        l = d["vo_danh"]["lech"]
        if not (isinstance(l, list) and len(l) == 2 and all(_la_so(v, nguyen=True) for v in l) and l[0] <= l[1]):
            loi.append(f"vo_danh.lech: cần dạng [nhỏ, lớn] gồm hai số nguyên (được âm), nhỏ ≤ lớn; đang là {l!r}")
    if _dt(loi, "tran_npc", d["tran_npc"], ("co_ban", "moi_tang", "toi_thieu", "toi_da")):
        t = d["tran_npc"]
        _so(loi, "tran_npc.co_ban", t["co_ban"], 0, 100)
        _so(loi, "tran_npc.moi_tang", t["moi_tang"], 0, 100)
        _so(loi, "tran_npc.toi_thieu", t["toi_thieu"], 0, 100)
        _so(loi, "tran_npc.toi_da", t["toi_da"], 0, 100)
        if _la_so(t["toi_thieu"]) and _la_so(t["toi_da"]) and t["toi_thieu"] > t["toi_da"]:
            loi.append("tran_npc: toi_thieu phải ≤ toi_da")
    th = d["thuong"]
    if isinstance(th, dict) and _la_so(n, 4, 64, True) and not n & (n - 1):
        can = ["vo_dich"] + [f"top_{1 << i}" for i in range(n.bit_length() - 1, 0, -1)]
        _dt(loi, "thuong", th, can)
        for nhan in can:
            x = th.get(nhan)
            if not isinstance(x, dict):
                continue
            for k in ("cong_hien", "linh_thach", "tu_vi", "danh_tieng"):
                if k in x:
                    _so(loi, f"thuong.{nhan}.{k}", x[k], 0, nguyen=True)
            if "vat_pham" in x and not (isinstance(x["vat_pham"], list) and all(isinstance(m, str) for m in x["vat_pham"])):
                loi.append(f"thuong.{nhan}.vat_pham: phải là danh sách mã vật phẩm")
    elif not isinstance(th, dict):
        loi.append("thuong: phải là đối tượng {nhãn hạng: phần thưởng}")
    return loi


LOAI_COT_TRUYEN = ("thang_nguoi", "thang_so", "gap_npc")


def _loi_cot_truyen(loi, ct):
    if not isinstance(ct, dict):
        loi.append("cot_truyen: phải là đối tượng {mã kịch bản: {loai, gia_tri, noi}}")
        return
    for ma, m in ct.items():
        duong = f"cot_truyen.{ma}"
        if not ma.startswith("cot_truyen_"):
            loi.append(f"{duong}: mã kịch bản phải bắt đầu bằng cot_truyen_")
        if not _dt(loi, duong, m, ("loai", "gia_tri", "noi")):
            continue
        if m["loai"] not in LOAI_COT_TRUYEN:
            loi.append(f"{duong}.loai: phải là một trong {', '.join(LOAI_COT_TRUYEN)}")
        elif m["loai"] == "thang_so":
            _so(loi, f"{duong}.gia_tri", m["gia_tri"], 1, nguyen=True)
        elif not (isinstance(m["gia_tri"], str) and m["gia_tri"].strip()):
            loi.append(f"{duong}.gia_tri: cần chữ (tên địch hoặc mã NPC)")
        if not (isinstance(m["noi"], str) and m["noi"].strip()):
            loi.append(f"{duong}.noi: cần mã địa điểm trên bản đồ")


def _loi_the_gioi(d):
    loi = []
    if not _dt(loi, "the_gioi", d, ("nhiem_vu", "dien_vo", "bao_kho", "tang_kinh", "dia_diem")):
        return loi
    for nhom in ("nhiem_vu", "dien_vo"):
        if not _ds(loi, nhom, d[nhom]):
            continue
        khoa = ("ten", "chenh_tang", "cong_hien", "linh_thach" if nhom == "nhiem_vu" else "danh_tieng")
        for i, m in enumerate(d[nhom], 1):
            ten = f"{nhom}[{i}]"
            if not _dt(loi, ten, m, khoa):
                continue
            _chuoi(loi, f"{ten}.ten", m["ten"])
            _so(loi, f"{ten}.chenh_tang", m["chenh_tang"], -8, 8, nguyen=True)
            _doan(loi, f"{ten}.cong_hien", m["cong_hien"], True)
            if nhom == "nhiem_vu":
                _doan(loi, f"{ten}.linh_thach", m["linh_thach"], True)
            else:
                _so(loi, f"{ten}.danh_tieng", m["danh_tieng"], 0, nguyen=True)
    pham = ("Phàm", "Hoàng", "Huyền")  # Địa phẩm không đổi được
    if _dt(loi, "bao_kho", d["bao_kho"], ("he_so_gia", "pham")):
        _so(loi, "bao_kho.he_so_gia", d["bao_kho"]["he_so_gia"], 0.01)
        if _ds(loi, "bao_kho.pham", d["bao_kho"]["pham"]) and not set(map(str, d["bao_kho"]["pham"])) <= set(pham):
            loi.append("bao_kho.pham: chỉ gồm Phàm, Hoàng, Huyền")
    if _dt(loi, "tang_kinh", d["tang_kinh"], ("he_so_gia", "pham")):
        _so(loi, "tang_kinh.he_so_gia", d["tang_kinh"]["he_so_gia"], 0.01)
        if _dt(loi, "tang_kinh.pham", d["tang_kinh"]["pham"], ("ngoai_mon", "noi_mon")):
            for bac, ds in d["tang_kinh"]["pham"].items():
                if not isinstance(ds, list) or not set(map(str, ds)) <= set(pham):
                    loi.append(f"tang_kinh.pham.{bac}: danh sách chỉ gồm Phàm, Hoàng, Huyền")
    ct = d.get("chan_truyen")  # tùy chọn: không có = Chân truyền chưa có đồ
    if ct is not None and _dt(loi, "chan_truyen", ct, ("bao_kho_pham", "tang_kinh_pham", "ban_menh", "tran_tong")):
        for k in ("bao_kho_pham", "tang_kinh_pham"):
            if _ds(loi, f"chan_truyen.{k}", ct[k]) and not set(map(str, ct[k])) <= set(pham + ("Địa",)):
                loi.append(f"chan_truyen.{k}: danh sách chỉ gồm Phàm, Hoàng, Huyền, Địa")
        if _dt(loi, "chan_truyen.ban_menh", ct["ban_menh"], ("he_so_moi_canh_gioi", "cong_hien")):
            _so(loi, "chan_truyen.ban_menh.he_so_moi_canh_gioi", ct["ban_menh"]["he_so_moi_canh_gioi"], 0)
            _so(loi, "chan_truyen.ban_menh.cong_hien", ct["ban_menh"]["cong_hien"], 0, nguyen=True)
        if _dt(loi, "chan_truyen.tran_tong", ct["tran_tong"], ("ma", "han_thang", "cong_hien")):
            _ds(loi, "chan_truyen.tran_tong.ma", ct["tran_tong"]["ma"])
            _so(loi, "chan_truyen.tran_tong.han_thang", ct["tran_tong"]["han_thang"], 1, nguyen=True)
            _so(loi, "chan_truyen.tran_tong.cong_hien", ct["tran_tong"]["cong_hien"], 0, nguyen=True)
    dd = d["dia_diem"]
    if _dt(loi, "dia_diem", dd, ("moc", "thuong_phap_bao")):
        if not isinstance(dd["moc"], dict):
            loi.append("dia_diem.moc: phải là đối tượng {mã sự kiện: tầng}")
        else:
            for ma, level in dd["moc"].items():
                _so(loi, f"dia_diem.moc.{ma}", level, 1, nguyen=True)
        if "hoi_sau" in dd:
            _doan(loi, "dia_diem.hoi_sau", dd["hoi_sau"], True)
            if isinstance(dd["hoi_sau"], list) and dd["hoi_sau"][:1] == [0]:
                loi.append("dia_diem.hoi_sau: số tháng phải từ 1 trở lên")
        if dd["thuong_phap_bao"] not in (None, "Phàm", "Hoàng", "Huyền", "Địa"):
            loi.append("dia_diem.thuong_phap_bao: phải là null, Phàm, Hoàng, Huyền hoặc Địa")
    if "cot_truyen" in d:
        _loi_cot_truyen(loi, d["cot_truyen"])
    if "tai_xuat" in d:
        if _dt(loi, "tai_xuat", d["tai_xuat"], ("them_tang",)):
            _so(loi, "tai_xuat.them_tang", d["tai_xuat"]["them_tang"], 0, nguyen=True)
    return loi


KIEM = {"dai_bi": _loi_dai_bi, "the_gioi": _loi_the_gioi, "bi_canh": _loi_bi_canh, "tong_mon": _loi_tong_mon, "vat_pham": _loi_vat_pham, "chien_dau": _loi_chien_dau, "tu_luyen": _loi_tu_luyen, "canh_gioi": _loi_canh_gioi, "linh_can": _loi_linh_can,
        "chi_so_nhan_vat": _loi_chi_so_nhan_vat, "cong_phap": _loi_cong_phap,
        "su_kien": _loi_su_kien, "dot_pha": _loi_dot_pha, "loi_ke_api": _loi_loi_ke_api}


# ---------- Đọc ----------

DUOC_TRONG = ("tong_mon", "bi_canh", "the_gioi", "dai_bi")

def _doc_tho(ten, thu_muc):
    """Trả về (dữ liệu hoặc None, danh sách lỗi)."""
    duong_dan = Path(thu_muc) / f"{ten}.json"
    try:
        tho = duong_dan.read_text(encoding="utf-8-sig")
        if ten in DUOC_TRONG and not tho.strip():
            return None, []  # chưa dán nội dung: tính năng đó chưa mở
        d = json.loads(tho)
    except OSError as e:
        return None, [f"không đọc được file ({e.strerror or e})"]
    except ValueError as e:
        return None, [f"JSON hỏng ({e})"]
    loi = KIEM[ten](d)
    return (None if loi else d), loi


def doc(ten, thu_muc=THU_MUC_CHI_SO):
    """Đọc data/chi_so/<ten>.json. Sai thì ném LoiChiSo nói rõ chỗ sai."""
    d, loi = _doc_tho(ten, thu_muc)
    if loi:
        raise LoiChiSo(f"data/chi_so/{ten}.json có lỗi:\n- " + "\n- ".join(loi))
    return d


def kiem_tra_tat_ca(thu_muc=THU_MUC_CHI_SO):
    """Danh sách lỗi của mọi file chỉ số, kể cả các chỗ phải khớp giữa các file. Rỗng = ổn."""
    loi, du_lieu = [], {}
    for ten in KIEM:
        du_lieu[ten], l = _doc_tho(ten, thu_muc)
        loi += [f"{ten}.json: {x}" for x in l]
    if du_lieu["canh_gioi"] and du_lieu["cong_phap"]:
        ten_canh = {r["name"] for r in du_lieu["canh_gioi"]}
        loi += [f"cong_phap.json: phẩm {p} yêu cầu cảnh giới '{v['canh_gioi']}' không có trong canh_gioi.json"
                for p, v in du_lieu["cong_phap"]["pham"].items() if v["canh_gioi"] not in ten_canh]
    if du_lieu["canh_gioi"] and du_lieu["dot_pha"]:
        can, co = len(du_lieu["canh_gioi"]) - 1, len(du_lieu["dot_pha"]["ti_le_phan_tram"])
        if can != co:
            loi.append(f"dot_pha.json: ti_le_phan_tram có {co} số, nhưng có {can} lần đột phá giữa các cảnh giới")
    if du_lieu["vat_pham"] and du_lieu["chien_dau"]:
        if du_lieu["vat_pham"]["dan_giam_thang"][-1] < du_lieu["chien_dau"]["duong_thuong"]["toi_da"]:
            loi.append("vat_pham.json: đan Địa phẩm (dan_giam_thang[4]) phải ≥ duong_thuong.toi_da trong chien_dau.json "
                       "để chữa khỏi hoàn toàn")
    return loi
