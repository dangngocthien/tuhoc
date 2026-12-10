"""Logic tu luyện thuần Python: không phụ thuộc Flask hay database."""
import json
from pathlib import Path

REALMS_FILE = Path(__file__).resolve().parent.parent / "data" / "realms.json"

LINH_LUC_MOI_DO_KHO = 10  # linh lực của một việc = độ khó × số này
TU_VI_TANG_DAU = 100      # tu vi cần để lên từ tầng 1 lên tầng 2
HE_SO_TANG = 1.3          # mỗi tầng cần gấp ngần này lần tầng trước


def load_realms(path=REALMS_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def max_level(realms):
    return sum(r["tang"] for r in realms)


def tu_vi_can(level):
    """Tu vi cần để lên tầng kế tiếp, tính từ tầng `level` (bắt đầu từ 1)."""
    return round(TU_VI_TANG_DAU * HE_SO_TANG ** (level - 1))


def ten_canh_gioi(level, realms):
    """Trả về (tên cảnh giới, tầng trong cảnh giới đó) của `level`."""
    con_lai = level
    for realm in realms:
        if con_lai <= realm["tang"]:
            return realm["name"], con_lai
        con_lai -= realm["tang"]
    raise ValueError(f"level {level} vượt quá cảnh giới cao nhất")


def linh_luc_viec(difficulty):
    """Linh lực của một việc đã hoàn thành."""
    return difficulty * LINH_LUC_MOI_DO_KHO


def cong_tu_vi(level, tu_vi, linh_luc, realms):
    """Cộng linh lực vào tu vi và tự lên tầng khi đủ.

    Trả về (level mới, tu vi mới, số tầng đã lên).
    """
    toi_da = max_level(realms)
    tu_vi += linh_luc
    len_tang = 0
    while level < toi_da and tu_vi >= tu_vi_can(level):
        tu_vi -= tu_vi_can(level)
        level += 1
        len_tang += 1
    if level == toi_da:
        tu_vi = min(tu_vi, tu_vi_can(level))
    return level, tu_vi, len_tang
