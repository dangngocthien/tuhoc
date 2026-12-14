"""Chiến đấu theo lượt. Thuần Python, số liệu ở data/chi_so/chien_dau.json."""
import json
import math
import random

from game import cau_hinh, chi_so

CD = cau_hinh.doc("chien_dau")
KHAC = {"Kim": "Mộc", "Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim"}
BIEN_DI = {"Lôi", "Băng", "Phong", "Quang", "Ám"}


def he_so_he(cong, thu):
    if KHAC.get(cong) == thu:
        return CD["khac"]
    if KHAC.get(thu) == cong:
        return CD["bi_khac"]
    return CD["bien_di"] if cong in BIEN_DI else 1.0


def danh(ta, dich, rng, nhat_ky=None):
    """ta, dich: dict chỉ số kèm 'he'. Trả về True nếu ta thắng.

    nhat_ky (list, tùy chọn) nhận diễn biến để giao diện phát lại: ben 0 = ta ra đòn, 1 = địch;
    loai = bat_dau | danh | chi_mang | ne; st = sát thương; ta, dich = % máu còn lại sau đòn."""
    p = CD["phong_do_phan_tram"] / 100
    ben = (ta, dich)
    mau = [ta["khi_huyet"], dich["khi_huyet"]]
    nhan = [he_so_he(ta["he"], dich["he"]), he_so_he(dich["he"], ta["he"])]
    # Các khóa phù (pha_khac, loi_kich...) do vat_pham.ap_phu thêm vào ta.
    if ta.get("pha_khac") and KHAC.get(dich["he"]) == ta["he"]:
        nhan = [n + (1 - n) * ta["pha_khac"] / 100 for n in nhan]
    nhan = [n * rng.uniform(1 - p, 1 + p) for n in nhan]  # phong độ của trận
    mau[1] -= dich["khi_huyet"] * ta.get("loi_kich", 0) / 100
    khien = ta["khi_huyet"] * ta.get("ho_thuan", 0) / 100
    hoi = ta.get("hoi_xuan", 0)
    cho = [100 / ta["toc_danh"], 100 / dich["toc_danh"]]

    def ghi(ben_danh, loai, st=0):
        if nhat_ky is None:
            return
        pt = [math.ceil(max(0, m) / x["khi_huyet"] * 100) for m, x in zip(mau, ben)]
        nhat_ky.append({"ben": ben_danh, "loai": loai, "st": round(st), "ta": min(100, pt[0]), "dich": pt[1]})

    ghi(0, "bat_dau")
    for _ in range(CD["don_toi_da"]):
        i = 0 if cho[0] < cho[1] or (cho[0] == cho[1] and rng.random() < 0.5) else 1
        x, y = ben[i], ben[1 - i]
        cho[i] += 100 / x["toc_danh"]
        if rng.random() * 100 < y["ne"]:
            ghi(i, "ne")
            continue
        st = CD["he_so_sat_thuong"] * x["cong"] ** 2 / (x["cong"] + y["thu"]) * nhan[i]
        loai = "danh"
        if rng.random() * 100 < x["ti_le_chi_mang"]:
            st *= x["st_chi_mang"] / 100
            loai = "chi_mang"
        if i == 0:
            mau[1] -= st
            ghi(i, loai, st)
        else:
            mau[1] -= st * ta.get("phan_chan", 0) / 100
            do = min(khien, st)
            khien -= do
            mau[0] -= st - do
            if mau[0] <= 0:
                ghi(i, loai, st - do)
                return False
            if hoi and mau[0] < 0.3 * ta["khi_huyet"]:
                mau[0] += ta["khi_huyet"] * hoi / 100
                hoi = 0
            ghi(i, loai, st - do)
        if mau[1] <= 0:
            return True
    return mau[0] / ta["khi_huyet"] > mau[1] / dich["khi_huyet"]


def thang_duong_thuong(chenh_tang):
    """Số tháng dưỡng thương khi thua. chenh_tang = số tầng địch hơn ta (âm nếu địch yếu hơn)."""
    d = CD["duong_thuong"]
    moi = d["moi_tang_manh_hon"] if chenh_tang > 0 else d["moi_tang_yeu_hon"]
    return math.floor(max(d["toi_thieu"], min(d["toi_da"], d["co_ban"] + chenh_tang * moi)) + 0.5)


def ti_le_thang(ta, dich):
    rng = random.Random(0)
    n = CD["so_tran_mo_phong"]
    return round(100 * sum(danh(ta, dich, rng) for _ in range(n)) / n)


def doc_noi_dung(ten):
    """Tệp trống hoặc hỏng thì trả về [] để game vẫn chạy."""
    try:
        d = json.loads((cau_hinh.THU_MUC_NOI_DUNG / "chien_dau" / f"{ten}.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    return [x for x in d if isinstance(x, dict)] if isinstance(d, list) else []


def chon_ten(realms, cr, hang, rng, tranh=()):
    ds = [x for x in doc_noi_dung("dich") if x.get("canh_gioi") == realms[cr]["name"]
          and x.get("hang") == hang and x.get("ten") and x["ten"] not in tranh]
    x = rng.choice(ds) if ds else {}
    return {"ten": x.get("ten", "Yêu thú"), "he": x.get("he", "Vô"), "mo_ta": x.get("mo_ta", "")}


def quay_linh_can(ti_le, rng):
    """Vị trí bậc linh căn (0 = tam ... 3 = biến dị), cùng tỉ lệ như của người chơi."""
    return rng.choices(range(len(ti_le)), weights=ti_le)[0]


def tao_dich(stats, level, cr, bac, goc, rng):
    """Chỉ số = gốc theo tu vi × linh căn × phong độ (× át chủ bài), không quá mức trần."""
    can = CD["linh_can_dich"][bac]["he_so"]
    phong_do = rng.uniform(*CD["phong_do_dich"])
    at = rng.random() * 100 < CD["at_chu_bai_phan_tram"]
    manh = min(CD["suc_manh_toi_da"], can * phong_do * (CD["at_chu_bai_he_so"] if at else 1))
    d = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(stats, level, cr)}
    for k in ("khi_huyet", "cong", "thu"):
        d[k] *= manh
    d.update(goc, level=level, bac=bac, phong_do=phong_do, at_chu_bai=at)
    return d


def dau_tap(ta, stats, level, cr, ti_le_bac, ten, he, rng, nhat_ky=None):
    """Đấu tập: tạo địch ở tầng `level` (cảnh giới thứ `cr`) rồi đánh một trận. Trả về (thắng, địch).

    Chỉ tính toán, không đụng DB nên thua không có hậu quả: không dưỡng thương, không rơi đồ,
    không kết thù, không tốn lượt. Nơi gọi tự quyết định có áp hậu quả nào khác hay không."""
    d = tao_dich(stats, level, cr, quay_linh_can(ti_le_bac, rng), {"ten": ten, "he": he}, rng)
    return danh(ta, d, rng, nhat_ky), d


def level_ke_thu(level, bac, so_thang, toi_da):
    """Kẻ thù cũ lên tầng theo tháng tu luyện, trần do linh căn."""
    them = min(CD["linh_can_dich"][bac]["tang_toi_da"], so_thang // CD["thang_moi_tang_ke_thu"])
    return min(toi_da, level + them)


def loi_ke(thang, rng):
    ds = [x["text"] for x in doc_noi_dung("loi_ke") if x.get("thang") is thang and x.get("text")]
    return rng.choice(ds) if ds else ("Ngươi giành phần thắng." if thang else "Ngươi bại trận, phải lui về dưỡng thương.")
