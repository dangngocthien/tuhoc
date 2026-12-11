"""Quay linh căn kiểu gacha (không bảo hiểm). Thuần Python."""
import random

from game import cau_hinh


def load_roots():
    return cau_hinh.doc("linh_can")


def quay(roots, rng=random):
    """Quay một linh căn. Trả về {"sao", "ten", "he": [...], "he_so"}."""
    bac = rng.choices(roots["bac"], weights=[b["ti_le"] for b in roots["bac"]])[0]
    he = rng.sample(roots[bac["nhom"]], bac["so_he"])
    return {"sao": bac["sao"], "ten": bac["ten"], "he": he, "he_so": bac["he_so"]}
