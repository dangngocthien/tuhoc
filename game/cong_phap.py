"""Đọc và kiểm tra công pháp trong data/cong_phap/*.json. Thuần Python.

Nội dung do người dùng dán vào (AI khác viết), nên mục nào sai thì bỏ qua
và ghi lại lỗi, không làm sập trang.
"""
import json
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent.parent / "data" / "cong_phap"
TEP = ["pham.json", "hoang.json", "huyen.json", "dia.json"]
VO_HE = "Vô"
PHAI = {"tu_luyen": "Tu luyện", "chien_dau": "Chiến đấu"}
HE = ["Kim", "Mộc", "Thủy", "Hỏa", "Thổ", "Lôi", "Băng", "Phong", "Quang", "Ám", VO_HE]
CHI_SO = {"khi_huyet", "cong", "thu", "toc_danh", "ti_le_chi_mang", "st_chi_mang", "ne"}

# Số liệu chuẩn theo phẩm (giống prompt đã đưa cho AI viết nội dung).
PHAM = {
    "Phàm":  {"canh_gioi": "Luyện Khí",  "gia": 30,   "tu_luyen": 1.5, "chien_dau": 1.3, "vo": 1.2},
    "Hoàng": {"canh_gioi": "Trúc Cơ",    "gia": 150,  "tu_luyen": 5,   "chien_dau": 4,   "vo": 3},
    "Huyền": {"canh_gioi": "Kim Đan",    "gia": 500,  "tu_luyen": 18,  "chien_dau": 14,  "vo": 10},
    "Địa":   {"canh_gioi": "Nguyên Anh", "gia": 1500, "tu_luyen": 60,  "chien_dau": 45,  "vo": 30},
}


def _doc_tep(path):
    van_ban = path.read_text(encoding="utf-8-sig").strip()
    # AI hay bọc JSON trong ``` nên bỏ các dòng đó đi.
    van_ban = "\n".join(d for d in van_ban.splitlines() if not d.strip().startswith("```"))
    return json.loads(van_ban) if van_ban.strip() else []


def _loi_cua(muc):
    """Trả về mô tả lỗi của một công pháp, hoặc None nếu hợp lệ."""
    if not isinstance(muc, dict):
        return "không phải một đối tượng"
    for truong in ["ma", "ten", "he", "pham", "phai", "he_so", "gia", "buff"]:
        if truong not in muc:
            return f"thiếu trường '{truong}'"
    if not isinstance(muc["ma"], str) or not muc["ma"].replace("_", "").isalnum() or len(muc["ma"]) > 60:
        return "'ma' phải gồm chữ, số, dấu gạch dưới (tối đa 60 ký tự)"
    if muc["he"] not in HE:
        return f"hệ lạ: {muc['he']}"
    if muc["pham"] not in PHAM:
        return f"phẩm lạ: {muc['pham']}"
    if muc["phai"] not in PHAI:
        return f"phái lạ: {muc['phai']}"
    la_so = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0
    if not la_so(muc["he_so"]) or not la_so(muc["gia"]):
        return "'he_so' và 'gia' phải là số dương"
    buff = muc["buff"]
    if not isinstance(buff, dict) or not set(buff) <= CHI_SO or not all(map(la_so, buff.values())):
        return "'buff' có khóa lạ hoặc giá trị không phải số dương"
    return None


def load_cong_phap(thu_muc=THU_MUC):
    """Trả về (dict mã -> công pháp, danh sách lỗi)."""
    ket_qua, loi = {}, []
    for ten_tep in TEP:
        path = Path(thu_muc) / ten_tep
        if not path.exists():
            continue
        try:
            ds = _doc_tep(path)
        except (ValueError, UnicodeError) as e:
            loi.append(f"{ten_tep}: JSON hỏng ({e})")
            continue
        if not isinstance(ds, list):
            loi.append(f"{ten_tep}: phải là một mảng [ ... ]")
            continue
        for vi_tri, muc in enumerate(ds, 1):
            l = _loi_cua(muc)
            if l is None and muc["ma"] in ket_qua:
                l = "trùng mã"
            if l:
                ma = muc.get("ma", "?") if isinstance(muc, dict) else "?"
                loi.append(f"{ten_tep}, mục {vi_tri} ({ma}): {l}")
                continue
            # Yêu cầu cảnh giới lấy theo phẩm để không bị gõ sai trong JSON.
            ket_qua[muc["ma"]] = {**muc, "yeu_cau_canh_gioi": PHAM[muc["pham"]]["canh_gioi"],
                                  "mo_ta": str(muc.get("mo_ta", ""))}
    return ket_qua, loi


def hop_he(cp, linh_can):
    return cp["he"] == VO_HE or bool(linh_can and cp["he"] in linh_can["he"])


def du_canh_gioi(cp, chi_so_canh_gioi, realms):
    ten = [r["name"] for r in realms]
    return chi_so_canh_gioi >= ten.index(cp["yeu_cau_canh_gioi"])
