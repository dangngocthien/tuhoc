"""Tông Môn Đại Bỉ: bảng đấu, NPC tu luyện theo tháng, các vòng. Thuần Python, không Flask, không DB.

Số liệu ở data/chi_so/dai_bi.json (để trống = chưa mở), chữ ở data/noi_dung/dai_bi/.
Người dự: đệ tử từ Ngoại môn trở lên. Tạp dịch chỉ xem bảng xếp hạng.
"""
import json
import random

from game import cau_hinh

THU_MUC = cau_hinh.THU_MUC_NOI_DUNG / "dai_bi"
BAC_DU = ("ngoai_mon", "noi_mon", "chan_truyen", "thanh_tu")
HE = ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")


def load():
    return cau_hinh.doc("dai_bi")


def load_noi_dung(thu_muc=THU_MUC):
    """{'loi_ke': {...}, 'vo_danh': {...}}; tệp thiếu hay hỏng thì rỗng, game vẫn chạy bằng lời mặc định."""
    ra = {}
    for ten in ("loi_ke", "vo_danh"):
        try:
            x = json.loads((thu_muc / f"{ten}.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            x = {}
        ra[ten] = x if isinstance(x, dict) else {}
    return ra


def duoc_du(chuc_vi):
    return chuc_vi in BAC_DU


def nhan_hang(con):
    """Nhãn hạng của người bị loại khi còn `con` người (con = 1 là vô địch)."""
    return "vo_dich" if con == 1 else f"top_{con}"


def ten_hang(nhan):
    return "Vô địch" if nhan == "vo_dich" else "Top " + nhan.split("_")[1]


def cac_nhan(n):
    """Mọi nhãn hạng có thể có với bảng n người."""
    ra, m = ["vo_dich"], n
    while m >= 2:
        ra.append(f"top_{m}")
        m //= 2
    return ra


def level_npc(cfg, ma, thang, ky, max_level):
    """Tầng của NPC lõi ở kỳ `ky`: gốc + tháng tu luyện / số tháng mỗi tầng của tư chất + dao động theo seed kỳ."""
    x = cfg["npc"][ma]
    tc = cfg["tu_chat"][x["tu_chat"]]
    rng = random.Random(f"{ky}:{ma}")
    return min(max_level, x["level"] + thang // tc["thang_moi_tang"] + rng.randint(0, tc["dao_dong"]))


def _ten_vo_danh(nd, i, rng):
    vd = nd.get("vo_danh", {})
    ho = [x for x in vd.get("ho", []) if isinstance(x, str) and x] if isinstance(vd.get("ho"), list) else []
    ten = [x for x in vd.get("ten", []) if isinstance(x, str) and x] if isinstance(vd.get("ten"), list) else []
    return f"{rng.choice(ho)} {rng.choice(ten)}" if ho and ten else f"Đệ tử vô danh {i}"


def sinh_bang(cfg, nd, ky, thang, level_ta, max_level, ds_npc, ta=None):
    """Danh sách người dự (mỗi người: ten, level, he, ma, la_ta). `ta` = (tên, hệ) nếu người chơi dự, None nếu chỉ xem.

    NPC lõi mạnh nhất được chọn trước, còn thiếu thì lấp bằng đệ tử vô danh quanh tầng người chơi."""
    n = cfg["so_nguoi"]
    cho = n - (1 if ta else 0)
    npc = [{"ten": ds_npc.get(m, {}).get("ten", m), "level": level_npc(cfg, m, thang, ky, max_level),
            "he": ds_npc.get(m, {}).get("he") if ds_npc.get(m, {}).get("he") in HE else HE[0], "ma": m, "la_ta": False}
           for m in cfg["npc"]]
    npc = sorted(npc, key=lambda x: -x["level"])[:cho]
    rng = random.Random(f"{ky}:bang")
    lo, hi = cfg["vo_danh"]["lech"]
    for i in range(1, cho - len(npc) + 1):
        npc.append({"ten": _ten_vo_danh(nd, i, rng), "level": max(1, min(max_level, level_ta + rng.randint(lo, hi))),
                    "he": rng.choice(HE), "ma": None, "la_ta": False})
    if ta:
        npc.append({"ten": ta[0], "level": level_ta, "he": ta[1], "ma": None, "la_ta": True})
    return npc


def bat_dau(bang):
    """Trạng thái giải đấu mới. `ta` là chỉ số người chơi trong bảng, None nếu chỉ xem."""
    ta = next((i for i, x in enumerate(bang) if x["la_ta"]), None)
    return {"bang": bang, "ta": ta, "con": None, "loai": []}


def xep_bia(bang, rng):
    """(chỉ số người qua vòng đo bia, chỉ số người rớt): nửa số người có tầng cao nhất qua; hòa thì ngẫu nhiên."""
    thu_tu = sorted(range(len(bang)), key=lambda i: (-bang[i]["level"], rng.random()))
    nua = len(bang) // 2
    return thu_tu[:nua], thu_tu[nua:]


def cap_dau(con, bang):
    """Ghép cặp kiểu hạt giống: mạnh nhất gặp yếu nhất."""
    s = sorted(con, key=lambda i: -bang[i]["level"])
    return [(s[i], s[-1 - i]) for i in range(len(s) // 2)]


def thang_npc(cfg, la, lb, rng):
    """True nếu người tầng `la` thắng người tầng `lb` (trận không có người chơi)."""
    t = cfg["tran_npc"]
    p = max(t["toi_thieu"], min(t["toi_da"], t["co_ban"] + (la - lb) * t["moi_tang"]))
    return rng.random() * 100 < p


def tien_vong(cfg, state, rng, dau_ta):
    """Chạy một vòng, sửa `state` tại chỗ. `dau_ta(doi_thu: dict) -> bool` đánh trận của người chơi.

    Trả về {"loai": "bia"|"dau", "con_truoc", "doi_thu", "thang", "xong"}; xong = người chơi bị loại,
    hoặc giải kết thúc (cả khi chỉ xem)."""
    bang, ta = state["bang"], state["ta"]
    if state["con"] is None:
        qua, rot = xep_bia(bang, rng)
        state["con"] = qua
        if rot:
            state["loai"].append([nhan_hang(len(bang)), rot])
        return {"loai": "bia", "con_truoc": len(bang), "doi_thu": None,
                "thang": None if ta is None else ta in qua, "xong": ta is not None and ta not in qua}
    m, thang_ta, doi = len(state["con"]), None, None
    thang, thua = [], []
    for a, b in cap_dau(state["con"], bang):
        if ta in (a, b):
            doi = b if a == ta else a
            thang_ta = bool(dau_ta(bang[doi]))
            w = ta if thang_ta else doi
        else:
            w = a if thang_npc(cfg, bang[a]["level"], bang[b]["level"], rng) else b
        thang.append(w)
        thua.append(b if w == a else a)
    state["con"] = thang
    state["loai"].append([nhan_hang(m), thua])
    if len(thang) == 1:
        state["loai"].append(["vo_dich", thang])
    xong = len(thang) == 1 or (ta is not None and ta not in thang)
    return {"loai": "dau", "con_truoc": m, "doi_thu": doi, "thang": thang_ta, "xong": xong}


def chay_het(cfg, state, rng):
    """Mô phỏng cả giải (cho người chỉ xem)."""
    while not (state["con"] is not None and len(state["con"]) == 1):
        tien_vong(cfg, state, rng, lambda d: False)


def nhan_cua(state, i):
    return next((nhan for nhan, ds in state["loai"] if i in ds), None)


def xep_hang(state):
    """Bảng xếp hạng cuối: vô địch trước, rồi từng nhóm bị loại từ muộn tới sớm; trong nhóm theo tầng giảm dần."""
    bang, ra = state["bang"], []
    for nhan, ds in reversed(state["loai"]):
        for i in sorted(ds, key=lambda i: -bang[i]["level"]):
            ra.append({"ten": bang[i]["ten"], "level": bang[i]["level"], "he": bang[i]["he"],
                       "la_ta": bang[i]["la_ta"], "hang": ten_hang(nhan)})
    return ra


def hieu_ung_thuong(t):
    """Một mục `thuong.<nhãn>` -> danh sách hiệu ứng cho engine (danh tiếng xử lý riêng)."""
    ra = [{"loai": k, "so": t[k]} for k in ("cong_hien", "linh_thach", "tu_vi") if t.get(k)]
    return ra + [{"loai": "vat_pham", "ma": m} for m in t.get("vat_pham", [])]


def ky_sau(chu_ky, thang):
    return (thang // chu_ky + 1) * chu_ky


def qua_ky(chu_ky, thang_truoc, thang_sau):
    """Số kỳ vừa đi qua; chỉ cần biết có hay không (nhiều kỳ chỉ xử lý kỳ gần nhất)."""
    return thang_sau // chu_ky > thang_truoc // chu_ky
