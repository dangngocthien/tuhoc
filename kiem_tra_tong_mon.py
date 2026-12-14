"""Kiểm tra nội dung data/noi_dung/tong_mon/chuong_1.json. Chạy: python kiem_tra_tong_mon.py"""
import json
import re

from game import tong_mon as tm, vat_pham as vp

NOI = ("vu_cong_duong", "khu_tap_dich", "phuong_thi", "khao_hach_dai", "tien_thanh", "son_mach", "ngoai_mon")
BUOC = {"bia_da": ("ten", "mo_ta", "thanh_cong", "that_bai"), "quan_su": ("ten", "mo_ta"),
        "loi_dai": ("ten", "mo_ta", "thanh_cong", "that_bai")}
LUA = {"nhan_nhin": ("nhan", "ket_qua"), "hoi_lo": ("nhan", "ket_qua"), "doi_chat": ("nhan", "ket_qua", "that_bai")}
NPC = ("ten", "vai", "chuc_danh", "tinh_cach", "xung_ho", "cau_cua_mieng", "dieu_khong_noi")


def kiem(d):
    loi = []

    def can(duong, *khoa):
        x = tm.chu(d, *khoa)
        if not x:
            loi.append(f"thiếu {duong}")
        elif re.search(r"\d", x):
            loi.append(f"{duong}: lời kể không được có chữ số")

    for n in NOI:
        can(f"dia_diem.{n}", "dia_diem", n)
    for k in ("ten", "do"):
        can(f"khao_hach.ngoai_mon.{k}", "khao_hach", "ngoai_mon", k)
    goc = ("khao_hach", "ngoai_mon", "buoc")
    for b, khoa in BUOC.items():
        for k in khoa:
            can(f"buoc.{b}.{k}", *goc, b, k)
    for c, khoa in LUA.items():
        for k in khoa:
            can(f"buoc.quan_su.lua_chon.{c}.{k}", *goc, "quan_su", "lua_chon", c, k)
    viec = d.get("viec_vat") if isinstance(d.get("viec_vat"), list) else []
    if not viec or not all(isinstance(v, dict) and tm.chu(v, "ten") and tm.chu(v, "ket_qua") for v in viec):
        loi.append("viec_vat: cần danh sách không rỗng, mỗi việc có ten và ket_qua")
    npc = [x for x in d.get("npc", []) if isinstance(x, dict)] if isinstance(d.get("npc"), list) else []
    if sorted(tm.chu(x, "vai") for x in npc) != ["dan_duong", "dong_minh", "phan_dien"]:
        loi.append("npc: cần đúng 3 người với vai phan_dien, dong_minh, dan_duong")
    for x in npc:
        for k in NPC:
            if not tm.chu(x, k):
                loi.append(f"npc {tm.chu(x, 'ten', mac_dinh='?')}: thiếu {k}")
        for k in ("gap_lan_dau", "sau_thang_chuc"):
            if not tm.chu(x, "loi", k):
                loi.append(f"npc {tm.chu(x, 'ten', mac_dinh='?')}: thiếu loi.{k}")
    return loi


def kiem_dong_mon(ds):
    """Kiểm tra dong_mon.json: danh sách đệ tử có tên, mã không trùng, hệ / vũ khí / tầng hợp lệ."""
    if not isinstance(ds, list):
        return ["dong_mon.json: file phải là một danh sách [...]"]
    loi, ma = [], set()
    for i, x in enumerate(ds):
        ten = tm.chu(x, "ten", mac_dinh=f"#{i}") if isinstance(x, dict) else f"#{i}"
        if not isinstance(x, dict):
            loi.append(f"dong_mon {ten}: phải là đối tượng {{...}}")
            continue
        for k in ("ma", "ten", "chuc_danh", "tinh_cach", "cau_cua_mieng", "tieu_su", "cong_phap"):
            if not tm.chu(x, k):
                loi.append(f"dong_mon {ten}: thiếu {k}")
        if x.get("he") not in tm.HE:
            loi.append(f"dong_mon {ten}: he phải là một trong {tm.HE}")
        if x.get("vu_khi") not in tm.VU_KHI:
            loi.append(f"dong_mon {ten}: vu_khi phải là một trong {tm.VU_KHI}")
        if not isinstance(x.get("level"), int) or not 1 <= x["level"] <= 81:
            loi.append(f"dong_mon {ten}: level phải là số nguyên 1 đến 81")
        if x.get("tu_chat") not in ("kem", "kha", "gioi", "thien_tai"):
            loi.append(f"dong_mon {ten}: tu_chat phải là kem, kha, gioi hoặc thien_tai")
        if not isinstance(x.get("phap_bao"), list):
            loi.append(f"dong_mon {ten}: phap_bao phải là danh sách (có thể rỗng)")
        if x.get("ma") in ma:
            loi.append(f"dong_mon: mã {x.get('ma')} bị trùng")
        ma.add(x.get("ma"))
    return loi


def kiem_npc(ds):
    """Kiểm tra npc.json: 9 NPC chương 2 đến 4, mỗi chương đủ ba vai, mã không trùng."""
    loi = []
    if not isinstance(ds, list):
        return ["npc.json: file phải là một danh sách [...]"]
    ds = [x for x in ds if isinstance(x, dict)]
    for chuong in (2, 3, 4):
        vai = sorted(tm.chu(x, "vai") for x in ds if x.get("chuong") == chuong)
        if vai != ["dan_duong", "dong_minh", "phan_dien"]:
            loi.append(f"chương {chuong}: cần đúng 3 người với vai phan_dien, dong_minh, dan_duong (đang có {vai})")
    ma = [tm.chu(x, "ma") for x in ds]
    if len(set(ma)) != len(ma):
        loi.append("npc: mã (ma) bị trùng")
    for x in ds:
        ten = tm.chu(x, "ten", mac_dinh="?")
        if x.get("chuong") not in (2, 3, 4):
            loi.append(f"npc {ten}: chuong phải là 2, 3 hoặc 4")
        for k in ("ma",) + NPC:
            if not tm.chu(x, k):
                loi.append(f"npc {ten}: thiếu {k}")
        for k in ("gap_lan_dau", "sau_thang_chuc"):
            if not tm.chu(x, "loi", k):
                loi.append(f"npc {ten}: thiếu loi.{k}")
        if x.get("he") not in (None, "Kim", "Mộc", "Thủy", "Hỏa", "Thổ"):
            loi.append(f"npc {ten}: he chỉ được là Kim, Mộc, Thủy, Hỏa, Thổ (hoặc bỏ trống)")
    return loi


if __name__ == "__main__":
    duong_dan = tm.THU_MUC / "chuong_1.json"
    tho = duong_dan.read_text(encoding="utf-8-sig") if duong_dan.exists() else ""
    if not tho.strip():
        print("chuong_1.json còn trống: game dùng chữ mặc định, chưa có NPC.")
    else:
        try:
            d = json.loads(tho)
            loi = kiem(d) if isinstance(d, dict) else ["file phải là một đối tượng {...}"]
        except ValueError as e:
            loi = [f"JSON hỏng: {e}"]
        print("\n".join(loi) or "Nội dung tông môn ổn.")
    tep_npc = tm.THU_MUC / "npc.json"
    tho = tep_npc.read_text(encoding="utf-8-sig") if tep_npc.exists() else ""
    if not tho.strip():
        print("npc.json còn trống: chưa có NPC chương 2 đến 4.")
    else:
        try:
            loi = kiem_npc(json.loads(tho))
        except ValueError as e:
            loi = [f"npc.json hỏng: {e}"]
        print("\n".join(loi) or "NPC chương 2 đến 4 ổn.")
    tep_dm = tm.THU_MUC / "dong_mon.json"
    tho = tep_dm.read_text(encoding="utf-8-sig") if tep_dm.exists() else ""
    if not tho.strip():
        print("dong_mon.json còn trống: Diễn Võ Trường dùng tên chung.")
    else:
        try:
            loi = kiem_dong_mon(json.loads(tho))
        except ValueError as e:
            loi = [f"dong_mon.json hỏng: {e}"]
        print("\n".join(loi) or "Đồng môn ổn.")
    cfg = tm.load()
    if not cfg:
        print("data/chi_so/tong_mon.json còn trống: tông môn chưa mở.")
    else:
        ds = vp.load()[0]
        for ma, b in cfg["bac"].items():
            if b["dan"] and b["dan"]["ma"] not in ds:
                print(f"tong_mon.json: bac.{ma}.dan.ma '{b['dan']['ma']}' không có trong đan dược")
