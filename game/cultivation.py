"""Logic tu luyện thuần Python: không phụ thuộc Flask hay database."""
import json
from pathlib import Path

REALMS_FILE = Path(__file__).resolve().parent.parent / "data" / "realms.json"

LINH_LUC_MOI_DO_KHO = 10  # linh lực gốc của một việc = độ khó × số này
HE_SO_TIEU_CANH = 1.12    # trong một cảnh giới, tầng sau cần gấp ngần này tầng trước


def load_realms(path=REALMS_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def max_level(realms):
    return sum(r["tang"] for r in realms)


def vi_tri(level, realms):
    """Trả về (chỉ số cảnh giới tính từ 0, tầng trong cảnh giới) của `level`."""
    con_lai = level
    for i, realm in enumerate(realms):
        if con_lai <= realm["tang"]:
            return i, con_lai
        con_lai -= realm["tang"]
    raise ValueError(f"level {level} vượt quá cảnh giới cao nhất")


def ten_canh_gioi(level, realms):
    """Trả về (tên cảnh giới, tầng trong cảnh giới đó) của `level`."""
    i, tang = vi_tri(level, realms)
    return realms[i]["name"], tang


def tu_vi_can(level, realms):
    """Tu vi cần để đầy tầng `level`.

    Cả cảnh giới cần `diem` điểm độ khó khi tu đúng phẩm công pháp (`he_so_chuan`),
    chia cho 9 tầng theo cấp số nhân.
    """
    i, tang = vi_tri(level, realms)
    realm = realms[i]
    tong = realm["diem"] * LINH_LUC_MOI_DO_KHO * realm["he_so_chuan"]
    phan = [HE_SO_TIEU_CANH ** k for k in range(realm["tang"])]
    return round(tong * phan[tang - 1] / sum(phan))


def linh_luc_viec(difficulty):
    """Linh lực gốc của một việc đã hoàn thành."""
    return difficulty * LINH_LUC_MOI_DO_KHO


def linh_luc_nhan(goc, he_so_linh_can, he_so_cong_phap):
    """Linh lực thực nhận khi hấp thụ."""
    return round(goc * he_so_linh_can * he_so_cong_phap)


def cho_dot_pha(level, tu_vi, realms):
    """Đã đầy tầng cuối của cảnh giới và còn cảnh giới phía trên."""
    i, tang = vi_tri(level, realms)
    return (tang == realms[i]["tang"] and i < len(realms) - 1
            and tu_vi >= tu_vi_can(level, realms))


def cong_tu_vi(level, tu_vi, linh_luc, realms):
    """Cộng linh lực vào tu vi, tự lên tầng nhưng không tự qua cảnh giới mới.

    Phần dư khi chờ đột phá được giữ lại. Trả về (level mới, tu vi mới, số tầng đã lên).
    """
    tu_vi += linh_luc
    len_tang = 0
    while True:
        i, tang = vi_tri(level, realms)
        if tang == realms[i]["tang"] or tu_vi < tu_vi_can(level, realms):
            break
        tu_vi -= tu_vi_can(level, realms)
        level += 1
        len_tang += 1
    if level == max_level(realms):
        tu_vi = min(tu_vi, tu_vi_can(level, realms))
    return level, tu_vi, len_tang


def dot_pha(level, tu_vi, realms):
    """Qua cảnh giới mới. Trả về (level mới, tu vi mới)."""
    if not cho_dot_pha(level, tu_vi, realms):
        raise ValueError("chưa đủ tu vi để đột phá")
    tu_vi -= tu_vi_can(level, realms)
    level, tu_vi, _ = cong_tu_vi(level + 1, 0, tu_vi, realms)
    return level, tu_vi
