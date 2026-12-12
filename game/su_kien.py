"""Sự kiện, cơ duyên và đột phá có xác suất: logic thuần Python, không phụ thuộc Flask.

Nội dung (lời kể) nằm trong data/noi_dung/su_kien/*.json; con số (tỉ lệ, phần thưởng) nằm trong data/chi_so/.
"""
import json
from pathlib import Path

from game import cau_hinh, cultivation as cv

THU_MUC = cau_hinh.THU_MUC_NOI_DUNG / "su_kien"
LOAI_TEP = ("thuong", "tieu", "trung", "dai", "thien", "dot_pha")
LOAI_THUONG = ("tu_vi", "linh_thach", "mat_linh_thach", "khong")
LOAI_CHUONG_NGAI = ("boss", "quai", "ke_thu", "bay")

# Mọi con số đọc từ data/chi_so/su_kien.json và dot_pha.json (tỉ lệ trong file ghi theo %).
_SK = cau_hinh.doc("su_kien")
_DP = cau_hinh.doc("dot_pha")

THANG_MOI_SU_KIEN = _SK["thang_moi_su_kien"]   # cứ ngần này tháng tu luyện thì có một sự kiện
TI_LE_CO_DUYEN = _SK["co_duyen_phan_tram"] / 100  # còn lại là sự kiện thường

# Đột phá đại cảnh giới: tỉ lệ thành công (%) khi lên Trúc Cơ, Kim Đan, ..., Độ Kiếp.
TI_LE_DOT_PHA = tuple(_DP["ti_le_phan_tram"])
BAO_HIEM = _DP["bao_hiem_phan_tram"]               # mỗi lần trượt, các lần sau cộng thêm ngần này %, đột phá được thì về 0
MAT_KHI_TRUOT = _DP["mat_khi_truot_phan_tram"] / 100  # đột phá trượt: mất ngần này × tu vi cần của tầng 9

THUONG_TU_VI = _SK["thuong"]["tu_vi_phan_tram"] / 100  # sự kiện thường "tu_vi": thưởng ngần này × tu vi cần của tầng
THUONG_LINH_THACH = tuple(_SK["thuong"]["linh_thach"])
THUONG_MAT_LINH_THACH = tuple(_SK["thuong"]["mat_linh_thach"])  # phạt nhẹ, không bao giờ âm

CAN_THAN_DE = _SK["can_than"]["de_hon_phan_tram"] / 100  # "Cẩn thận": dễ hơn ngần này nhưng chỉ nhận nửa thưởng
CAN_THAN_THUONG = _SK["can_than"]["thuong_phan_tram"] / 100
TI_LE_LAY_TOI_DA = _SK["can_than"]["lay_toi_da_phan_tram"] / 100

# Thứ tự từ thấp lên cao. trong = tỉ lệ rơi trong số cơ duyên (%), lay = tỉ lệ lấy được (%),
# tu_vi = thưởng so với tu vi cần của một tầng, linh thạch nhân theo cảnh giới (Luyện Khí ×1, Trúc Cơ ×2...).
CAP = {
    ma: {"ten": c["ten"], "trong": c["ti_le_roi_phan_tram"], "lay": c["ti_le_lay_phan_tram"],
         "linh_thach": tuple(c["linh_thach"]), "tu_vi": c["tu_vi_phan_tram"] / 100,
         "phat_linh_thach": tuple(c["phat_linh_thach"]) if c["phat_linh_thach"] else None,
         "phat_tu_vi": c["phat_tu_vi_phan_tram"] / 100, "bien_mat": c["bien_mat"]}
    for ma, c in _SK["cap"].items()
}


# ---------- Đọc và kiểm tra nội dung ----------

def _thieu(muc, khoa):
    return [f"thiếu hoặc rỗng '{k}'" for k in khoa if not isinstance(muc.get(k), str) or not muc[k].strip()]


def loi_muc(ten_tep, muc):
    """Danh sách lỗi của một mục (rỗng = hợp lệ)."""
    if not isinstance(muc, dict):
        return ["không phải đối tượng JSON"]
    if ten_tep == "dot_pha":
        return _thieu(muc, ("ma", "canh_gioi", "thanh_cong", "that_bai"))
    if ten_tep == "thuong":
        loi = _thieu(muc, ("ma", "ten", "noi_dung"))
        lc = muc.get("lua_chon")
        if not isinstance(lc, list) or not lc:
            return loi + ["'lua_chon' phải là danh sách không rỗng"]
        for i, c in enumerate(lc, 1):
            if not isinstance(c, dict):
                loi.append(f"lựa chọn {i} không phải đối tượng")
                continue
            loi += [f"lựa chọn {i}: {x}" for x in _thieu(c, ("nhan", "ket_qua"))]
            if c.get("loai") not in LOAI_THUONG:
                loi.append(f"lựa chọn {i}: 'loai' phải là một trong {', '.join(LOAI_THUONG)}")
        return loi
    loi = _thieu(muc, ("ma", "ten", "mo_ta"))
    bt = muc.get("bien_the")
    if not isinstance(bt, list) or not bt:
        return loi + ["'bien_the' phải là danh sách không rỗng"]
    for i, b in enumerate(bt, 1):
        if not isinstance(b, dict):
            loi.append(f"biến thể {i} không phải đối tượng")
            continue
        loi += [f"biến thể {i}: {x}" for x in _thieu(b, ("chuong_ngai", "thanh_cong", "that_bai"))]
        if b.get("loai") not in LOAI_CHUONG_NGAI:
            loi.append(f"biến thể {i}: 'loai' phải là một trong {', '.join(LOAI_CHUONG_NGAI)}")
    return loi


def load_su_kien(thu_muc=THU_MUC):
    """Trả về ({loại tệp: [mục hợp lệ]}, [lỗi]). Tệp thiếu thì coi như rỗng; mục lỗi bị bỏ qua."""
    data, loi = {}, []
    for ten in LOAI_TEP:
        data[ten] = []
        duong_dan = Path(thu_muc) / f"{ten}.json"
        if not duong_dan.exists():
            continue
        try:
            ds = json.loads(duong_dan.read_text(encoding="utf-8"))
            if not isinstance(ds, list):
                raise ValueError("phải là một mảng JSON")
        except (OSError, ValueError) as e:
            loi.append(f"{ten}.json: {e}")
            continue
        for muc in ds:
            vi_du = muc.get("ma", "?") if isinstance(muc, dict) else "?"
            sai = loi_muc(ten, muc)
            if sai:
                loi.append(f"{ten}.json [{vi_du}]: " + "; ".join(sai))
            else:
                data[ten].append(muc)
    return data, loi


# ---------- Đột phá đại cảnh giới ----------

def ti_le_dot_pha(level, realms, bao_hiem=0):
    """Tỉ lệ thành công (%) khi đột phá từ tầng cuối của cảnh giới hiện tại."""
    i = cv.vi_tri(level, realms)[0]
    return min(100, TI_LE_DOT_PHA[min(i, len(TI_LE_DOT_PHA) - 1)] + bao_hiem)


def thu_dot_pha(level, realms, bao_hiem, rng):
    """True nếu đột phá thành công."""
    return rng.random() * 100 < ti_le_dot_pha(level, realms, bao_hiem)


def tu_vi_mat_khi_truot(level, realms):
    return round(MAT_KHI_TRUOT * cv.tu_vi_can(level, realms))


def loi_ke_dot_pha(data, canh_gioi, thanh_cong):
    """Lời kể trong dot_pha.json; thiếu thì dùng câu mặc định."""
    for m in data.get("dot_pha", []):
        if m["canh_gioi"] == canh_gioi:
            return m["thanh_cong" if thanh_cong else "that_bai"]
    if thanh_cong:
        return f"Thiên địa chấn động, ngươi phá vỡ xiềng xích, bước vào {canh_gioi}."
    return f"Thiên kiếp quá mạnh, ngươi trọng thương lui lại, chưa thể bước vào {canh_gioi}."


# ---------- Chọn sự kiện ----------

def chon_su_kien(data, da_lay, rng):
    """Chọn sự kiện kế tiếp, hoặc None nếu không có nội dung nào dùng được.

    Cơ duyên chỉ rơi ở cấp có tỉ lệ rơi lớn hơn 0 (hiện là Tiểu và Trung; Đại và Thiên là sự kiện thế giới,
    tỉ lệ rơi 0). Cấp rơi trúng mà không có nội dung dùng được thì thành sự kiện thường.
    """
    if rng.random() < TI_LE_CO_DUYEN:
        thu_tu = list(CAP)
        cap = rng.choices(thu_tu, weights=[CAP[c]["trong"] for c in thu_tu])[0]
        ds = [m for m in data.get(cap, []) if m["ma"] not in da_lay]
        if ds:
            m = rng.choice(ds)
            return {"loai": "co_duyen", "cap": cap, "ma": m["ma"], "bv": rng.randrange(len(m["bien_the"]))}
    ds = data.get("thuong", [])
    if ds:
        return {"loai": "thuong", "ma": rng.choice(ds)["ma"]}
    return None


def tim(data, cho):
    """Mục dữ liệu ứng với sự kiện đang chờ, None nếu nội dung đã bị xóa hay đổi mã."""
    ten_tep = "thuong" if cho["loai"] == "thuong" else cho["cap"]
    return next((m for m in data.get(ten_tep, []) if m["ma"] == cho["ma"]), None)


def ti_le_lay(cap, chon="xong"):
    p = CAP[cap]["lay"] / 100
    return min(TI_LE_LAY_TOI_DA, p + CAN_THAN_DE) if chon == "can_than" else p


def _bien_the(m, cho):
    return m["bien_the"][cho["bv"] % len(m["bien_the"])]


def mo_ta(data, cho):
    """Nội dung để hiện thẻ sự kiện: tên, lời kể, các lựa chọn (kèm tỉ lệ với cơ duyên)."""
    m = tim(data, cho)
    if m is None:
        return None
    if cho["loai"] == "thuong":
        return {"ten": m["ten"], "cap": None, "noi_dung": m["noi_dung"],
                "lua_chon": [{"gia_tri": str(i), "nhan": c["nhan"], "ghi_chu": ""}
                             for i, c in enumerate(m["lua_chon"])]}
    cap = cho["cap"]
    return {"ten": m["ten"], "cap": CAP[cap]["ten"],
            "noi_dung": f"{m['mo_ta']} {_bien_the(m, cho)['chuong_ngai']}",
            "lua_chon": [
                {"gia_tri": "xong", "nhan": "Xông vào", "ghi_chu": f"thành công {round(ti_le_lay(cap) * 100)}%"},
                {"gia_tri": "can_than", "nhan": "Cẩn thận dò đường",
                 "ghi_chu": f"thành công {round(ti_le_lay(cap, 'can_than') * 100)}%, nửa phần thưởng"},
                {"gia_tri": "roi_di", "nhan": "Rời đi", "ghi_chu": "không được, không mất"}]}


# ---------- Giải quyết lựa chọn ----------

def _kq(text, thanh_cong=None, d_tu_vi=0, d_linh_thach=0, bien_mat=False):
    return {"text": text, "thanh_cong": thanh_cong, "d_tu_vi": d_tu_vi,
            "d_linh_thach": d_linh_thach, "bien_mat": bien_mat}


def giai_quyet(data, cho, chon, level, tu_vi, linh_thach, realms, rng):
    """Tính kết quả một lựa chọn. Không ghi gì ở đâu; trả None nếu lựa chọn hay sự kiện không hợp lệ.

    d_tu_vi, d_linh_thach có thể âm nhưng người gọi không để tu vi và linh thạch xuống dưới 0
    (ở đây đã giới hạn phần mất theo số đang có).
    """
    m = tim(data, cho)
    if m is None:
        return None
    nhan = cv.vi_tri(level, realms)[0] + 1  # hệ số theo cảnh giới
    tu_vi_tang = cv.tu_vi_can(level, realms)

    if cho["loai"] == "thuong":
        try:
            c = m["lua_chon"][int(chon)]
        except (ValueError, IndexError):
            return None
        loai = c["loai"]
        if loai == "tu_vi":
            return _kq(c["ket_qua"], True, d_tu_vi=round(THUONG_TU_VI * tu_vi_tang))
        if loai == "linh_thach":
            return _kq(c["ket_qua"], True, d_linh_thach=rng.randint(*THUONG_LINH_THACH) * nhan)
        if loai == "mat_linh_thach":
            return _kq(c["ket_qua"], False,
                       d_linh_thach=-min(linh_thach, rng.randint(*THUONG_MAT_LINH_THACH) * nhan))
        return _kq(c["ket_qua"])

    if chon not in ("xong", "can_than", "roi_di"):
        return None
    if chon == "roi_di":
        return _kq("Ngươi cân nhắc một lát rồi quay lưng rời đi, không mạo hiểm.")
    cfg, bv = CAP[cho["cap"]], _bien_the(m, cho)
    if rng.random() < ti_le_lay(cho["cap"], chon):
        he = CAN_THAN_THUONG if chon == "can_than" else 1
        return _kq(bv["thanh_cong"], True,
                   d_tu_vi=round(cfg["tu_vi"] * tu_vi_tang * he),
                   d_linh_thach=round(rng.randint(*cfg["linh_thach"]) * nhan * he),
                   bien_mat=cfg["bien_mat"])
    mat_lt = min(linh_thach, rng.randint(*cfg["phat_linh_thach"]) * nhan) if cfg["phat_linh_thach"] else 0
    return _kq(bv["that_bai"], False, d_tu_vi=-min(tu_vi, round(cfg["phat_tu_vi"] * tu_vi)),
               d_linh_thach=-mat_lt)
