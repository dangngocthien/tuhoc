"""Quay linh căn kiểu gacha (không bảo hiểm). Thuần Python."""
import json
import random
from pathlib import Path

ROOTS_FILE = Path(__file__).resolve().parent.parent / "data" / "roots.json"


def load_roots(path=ROOTS_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def quay(roots, rng=random):
    """Quay một linh căn. Trả về {"sao", "ten", "he": [...], "he_so"}."""
    bac = rng.choices(roots["bac"], weights=[b["ti_le"] for b in roots["bac"]])[0]
    he = rng.sample(roots[bac["nhom"]], bac["so_he"])
    return {"sao": bac["sao"], "ten": bac["ten"], "he": he, "he_so": bac["he_so"]}
