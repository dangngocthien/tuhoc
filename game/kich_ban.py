"""Engine kịch bản: đồ thị các nút, chạy theo dữ liệu JSON. Thuần Python, không import Flask hay DB.

Kịch bản: {"nut_dau": id, "nut": {id: nút}}. Mỗi nút có đúng MỘT trong bốn khóa loại:
  "lua_chon": [{"ma", "dieu_kien"?, "hieu_ung"?, "den"}]   dừng chờ người chơi chọn
  "dau": {"tran": [chenh_tang, ...], "thang": den, "thua": den}   đánh liên tiếp, thua một trận là dừng
  "kiem_tra": {"dieu_kien": {...}, "dung": den, "sai": den}
  "ket_thuc": "ten_ket_qua"
Mọi nút có thể có thêm "hieu_ung" (áp dụng khi vào nút). `den` là id nút, hoặc [{"ti_le", "den"}] cộng lại 100.
Điều kiện (mọi mục phải đúng): co, khong_co (danh sách cờ), level_min, linh_thach_min, thuong_max.
Hiệu ứng: engine tự xử lý "co" và "thuong"; loại khác (HIEU_UNG_NGOAI) trả về để nơi gọi áp dụng.
Kịch bản có "nut_that_bai" (địa điểm cơ duyên): thua một nút `dau` có "boss": true, hoặc thua lần thứ hai,
thì về thẳng nút đó, bỏ qua `thua` của nút.
Thêm nhánh, thêm vòng chỉ cần sửa JSON. Chỉ loại hiệu ứng mới mới phải sửa code.
"""
import copy

HIEU_UNG_SO = ("thuong", "linh_thach", "cong_hien", "tu_vi")   # có trường "so"
HIEU_UNG_NGOAI = ("linh_thach", "cong_hien", "tu_vi", "vat_pham")
DIEU_KIEN = ("co", "khong_co", "level_min", "linh_thach_min", "thuong_max")
LOAI_NUT = ("lua_chon", "dau", "kiem_tra", "ket_thuc")
TOI_DA_TU_DONG = 100


def bat_dau():
    """Trạng thái ban đầu (lưu được vào DB). `nut` là None cho tới lần `chay` đầu tiên."""
    return {"nut": None, "co": [], "thuong": 0, "buoc": 0}


def dat(dk, state, nc):
    """`nc` = {"level", "linh_thach"}. Điều kiện rỗng hay None là luôn đúng."""
    dk = dk or {}
    return (all(c in state["co"] for c in dk.get("co", []))
            and not any(c in state["co"] for c in dk.get("khong_co", []))
            and nc["level"] >= dk.get("level_min", 0)
            and nc["linh_thach"] >= dk.get("linh_thach_min", 0)
            and state["thuong"] <= dk.get("thuong_max", state["thuong"]))


def lua_chon_hien(kb, state, nc):
    """Các lựa chọn người chơi được chọn ở nút hiện tại (rỗng nếu nút không phải lua_chon)."""
    nut = kb["nut"].get(state["nut"], {})
    return [c["ma"] for c in nut.get("lua_chon", []) if dat(c.get("dieu_kien"), state, nc)]


def _den(den, rng):
    if isinstance(den, str):
        return den
    x, cong = rng.random() * 100, 0
    for d in den:
        cong += d["ti_le"]
        if x < cong:
            return d["den"]
    return den[-1]["den"]


def _ap(hieu_ung, state, ra):
    for h in hieu_ung or []:
        if h["loai"] == "co":
            if h["ten"] not in state["co"]:
                state["co"].append(h["ten"])
        elif h["loai"] == "thuong":
            state["thuong"] = max(0, state["thuong"] + h["so"])
        else:
            ra.append(h)


def chay(kb, state, chon, nc, dau, rng):
    """Chạy tới nút tiếp theo cần người chơi (hoặc kết thúc). Không sửa `state` truyền vào.

    `chon` là mã lựa chọn (None khi mới bắt đầu). `dau(chenh_tang)` đánh một trận, trả về True nếu thắng.
    Trả về None nếu lựa chọn không hợp lệ, ngược lại
    {"state", "hieu_ung": [hiệu ứng ngoài], "nhat_ky": [{"nut", "chon"?, "thang"?, "so_thang"?}],
     "xong": bool, "ket_qua": tên kết quả hoặc None}.
    """
    st, ra, nhat_ky = copy.deepcopy(state), [], []
    if st["nut"] is None:
        nxt = kb["nut_dau"]
    else:
        nut = kb["nut"][st["nut"]]
        c = next((c for c in nut.get("lua_chon", []) if c["ma"] == chon), None)
        if c is None or not dat(c.get("dieu_kien"), st, nc):
            return None
        _ap(c.get("hieu_ung"), st, ra)
        st["buoc"] += 1
        nhat_ky.append({"nut": st["nut"], "chon": chon})
        nxt = _den(c["den"], rng)
    for _ in range(TOI_DA_TU_DONG):
        st["nut"], nut = nxt, kb["nut"][nxt]
        _ap(nut.get("hieu_ung"), st, ra)
        if "ket_thuc" in nut:
            return {"state": st, "hieu_ung": ra, "nhat_ky": nhat_ky + [{"nut": nxt}],
                    "xong": True, "ket_qua": nut["ket_thuc"]}
        if "lua_chon" in nut:
            return {"state": st, "hieu_ung": ra, "nhat_ky": nhat_ky + [{"nut": nxt}],
                    "xong": False, "ket_qua": None}
        if "dau" in nut:
            d, so_thang = nut["dau"], 0
            for chenh in d["tran"]:
                if not dau(chenh):
                    break
                so_thang += 1
            thang = so_thang == len(d["tran"])
            nhat_ky.append({"nut": nxt, "thang": thang, "so_thang": so_thang})
            nxt = _den(d["thang"] if thang else d["thua"], rng)
            if not thang and "nut_that_bai" in kb:
                st["so_thua"] = st.get("so_thua", 0) + 1
                if d.get("boss") or st["so_thua"] >= 2:
                    nxt = kb["nut_that_bai"]
        else:
            k = nut["kiem_tra"]
            dung = dat(k["dieu_kien"], st, nc)
            nhat_ky.append({"nut": nxt, "thang": dung})
            nxt = _den(k["dung"] if dung else k["sai"], rng)
    raise ValueError(f"Kịch bản chạy quá {TOI_DA_TU_DONG} nút tự động liên tiếp (vòng lặp?)")


# ---- Kiểm tra dữ liệu (gọi lúc nạp kịch bản) ----

def _den_ra(den):
    return [den] if isinstance(den, str) else [d.get("den") for d in den if isinstance(d, dict)]


def _loi_den(loi, duong, den, nut):
    if isinstance(den, str):
        if den not in nut:
            loi.append(f"{duong}: trỏ tới nút '{den}' không tồn tại")
        return
    if not isinstance(den, list) or not den or not all(
            isinstance(d, dict) and isinstance(d.get("den"), str) and isinstance(d.get("ti_le"), (int, float))
            and not isinstance(d.get("ti_le"), bool) and d["ti_le"] > 0 for d in den):
        loi.append(f"{duong}: phải là id nút hoặc danh sách {{ti_le > 0, den}}")
        return
    if abs(sum(d["ti_le"] for d in den) - 100) > 0.01:
        loi.append(f"{duong}: ti_le cộng lại phải bằng 100")
    for d in den:
        if d["den"] not in nut:
            loi.append(f"{duong}: trỏ tới nút '{d['den']}' không tồn tại")


def _loi_dieu_kien(loi, duong, dk):
    if dk is None:
        return
    if not isinstance(dk, dict) or set(dk) - set(DIEU_KIEN):
        loi.append(f"{duong}: điều kiện chỉ được có các khóa {', '.join(DIEU_KIEN)}")
        return
    for k in ("co", "khong_co"):
        if k in dk and not (isinstance(dk[k], list) and all(isinstance(x, str) for x in dk[k])):
            loi.append(f"{duong}.{k}: phải là danh sách tên cờ")
    for k in ("level_min", "linh_thach_min", "thuong_max"):
        if k in dk and (isinstance(dk[k], bool) or not isinstance(dk[k], int)):
            loi.append(f"{duong}.{k}: phải là số nguyên")


def _loi_hieu_ung(loi, duong, hs):
    if hs is None:
        return
    if not isinstance(hs, list):
        loi.append(f"{duong}: phải là danh sách hiệu ứng")
        return
    for i, h in enumerate(hs):
        d = f"{duong}[{i}]"
        ten = h.get("loai") if isinstance(h, dict) else None
        if ten == "co":
            ok = isinstance(h.get("ten"), str) and h["ten"]
        elif ten in HIEU_UNG_SO:
            ok = isinstance(h.get("so"), int) and not isinstance(h["so"], bool)
        elif ten == "vat_pham":
            ok = isinstance(h.get("ma"), str) and h["ma"]
        else:
            loi.append(f"{d}: loại hiệu ứng '{ten}' không có")
            continue
        if not ok:
            loi.append(f"{d}: thiếu hoặc sai trường của loại '{ten}'")


def kiem_tra(kb):
    """Trả về danh sách lỗi (rỗng là hợp lệ). Bắt nút trỏ sai, nút cụt, nút mồ côi, vòng lặp tự động."""
    loi = []
    if not isinstance(kb, dict) or not isinstance(kb.get("nut"), dict) or not kb["nut"]:
        return ["kịch bản phải có 'nut' (từ điển nút, không rỗng) và 'nut_dau'"]
    nut = kb["nut"]
    if kb.get("nut_dau") not in nut:
        return [f"nut_dau '{kb.get('nut_dau')}' không có trong 'nut'"]
    ra = {}   # id -> các id nút kế tiếp
    for i, n in nut.items():
        d = f"nut.{i}"
        loai = [k for k in LOAI_NUT if isinstance(n, dict) and k in n]
        if len(loai) != 1:
            loi.append(f"{d}: phải có đúng một trong {', '.join(LOAI_NUT)}")
            continue
        _loi_hieu_ung(loi, f"{d}.hieu_ung", n.get("hieu_ung"))
        ra[i] = []
        if loai[0] == "ket_thuc":
            if not isinstance(n["ket_thuc"], str) or not n["ket_thuc"]:
                loi.append(f"{d}.ket_thuc: phải là tên kết quả")
        elif loai[0] == "lua_chon":
            ds, mas = n["lua_chon"], set()
            if not isinstance(ds, list) or not ds:
                loi.append(f"{d}.lua_chon: phải là danh sách không rỗng")
                continue
            for j, c in enumerate(ds):
                dc = f"{d}.lua_chon[{j}]"
                if not isinstance(c, dict) or not isinstance(c.get("ma"), str) or "den" not in c:
                    loi.append(f"{dc}: cần 'ma' (chuỗi) và 'den'")
                    continue
                if c["ma"] in mas:
                    loi.append(f"{dc}: mã '{c['ma']}' bị trùng trong cùng nút")
                mas.add(c["ma"])
                _loi_dieu_kien(loi, f"{dc}.dieu_kien", c.get("dieu_kien"))
                _loi_hieu_ung(loi, f"{dc}.hieu_ung", c.get("hieu_ung"))
                _loi_den(loi, f"{dc}.den", c["den"], nut)
                ra[i] += _den_ra(c["den"])
            if not any(isinstance(c, dict) and not c.get("dieu_kien") for c in ds):
                loi.append(f"{d}.lua_chon: phải có ít nhất một lựa chọn không kèm dieu_kien, nếu không người chơi có thể bị kẹt")
        elif loai[0] == "dau":
            x = n["dau"]
            if not (isinstance(x, dict) and isinstance(x.get("tran"), list) and x["tran"]
                    and all(isinstance(t, int) and not isinstance(t, bool) for t in x["tran"])
                    and "thang" in x and "thua" in x):
                loi.append(f"{d}.dau: cần 'tran' (danh sách số nguyên, không rỗng), 'thang', 'thua'")
                continue
            for k in ("thang", "thua"):
                _loi_den(loi, f"{d}.dau.{k}", x[k], nut)
                ra[i] += _den_ra(x[k])
        else:
            x = n["kiem_tra"]
            if not (isinstance(x, dict) and "dieu_kien" in x and "dung" in x and "sai" in x):
                loi.append(f"{d}.kiem_tra: cần 'dieu_kien', 'dung', 'sai'")
                continue
            _loi_dieu_kien(loi, f"{d}.kiem_tra.dieu_kien", x["dieu_kien"])
            for k in ("dung", "sai"):
                _loi_den(loi, f"{d}.kiem_tra.{k}", x[k], nut)
                ra[i] += _den_ra(x[k])
    if loi:
        return loi
    # Mồ côi: không tới được từ nut_dau
    thay, cho = set(), [kb["nut_dau"]] + [kb[k] for k in ("nut_that_bai",) if kb.get(k) in nut]
    while cho:
        i = cho.pop()
        if i not in thay:
            thay.add(i)
            cho += ra[i]
    for i in sorted(set(nut) - thay):
        loi.append(f"nut.{i}: không có đường nào dẫn tới (nút mồ côi)")
    # Cụt: nút tới được nhưng không đường nào dẫn tới ket_thuc
    toi_duoc_ket = {i for i in nut if "ket_thuc" in nut[i]}
    doi = True
    while doi:
        doi = False
        for i in thay - toi_duoc_ket:
            if any(j in toi_duoc_ket for j in ra[i]):
                toi_duoc_ket.add(i)
                doi = True
    for i in sorted(thay - toi_duoc_ket):
        loi.append(f"nut.{i}: không đường nào từ đây dẫn tới ket_thuc (nút cụt)")
    # Vòng lặp chỉ gồm nút tự động (dau, kiem_tra) sẽ chạy mãi không dừng
    tu_dong = {i for i in nut if "dau" in nut[i] or "kiem_tra" in nut[i]}
    mau = {}

    def dfs(i):
        mau[i] = 1
        for j in ra[i]:
            if j in tu_dong and (mau.get(j) == 1 or (j not in mau and dfs(j))):
                return True
        mau[i] = 2
        return False
    for i in sorted(tu_dong):
        if i not in mau and dfs(i):
            loi.append(f"nut.{i}: nằm trong vòng lặp toàn nút tự động (dau, kiem_tra), sẽ không dừng được")
            break
    return loi
