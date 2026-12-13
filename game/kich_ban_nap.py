"""Nạp kịch bản từ JSON và kiểm tra. Thuần Python, không import Flask hay DB.

Mỗi kịch bản gồm hai tệp CÙNG TÊN (tên = mã kịch bản, chỉ gồm a-z, 0-9, gạch dưới):
  data/chi_so/kich_ban/<ma>.json     cấu trúc đồ thị nút (định dạng ở game/kich_ban.py)
  data/noi_dung/kich_ban/<ma>.json   lời kể theo id nút:
      {"ten": "...", "nut": {id_nut: {"loi_ke": "...",
          lua_chon: "nhan": {ma_lua_chon: "nhãn nút bấm"},
          dau:      "thang": "...", "thua": "...",
          kiem_tra: "dung": "...", "sai": "..."}}}
Tệp cấu trúc để trống thì kịch bản đó bị bỏ qua (chưa dán nội dung). Có cấu trúc mà thiếu hay sai lời kể thì báo lỗi.
Mọi chữ không được có chữ số (con số do code tính).
"""
import json
import re
from pathlib import Path

from game import cau_hinh, kich_ban

THU_MUC_CAU_TRUC = cau_hinh.THU_MUC_CHI_SO / "kich_ban"
THU_MUC_NOI_DUNG = cau_hinh.THU_MUC_NOI_DUNG / "kich_ban"
MA = re.compile(r"[a-z0-9_]+")
KHOA_CHU = {"dau": ("thang", "thua"), "kiem_tra": ("dung", "sai")}


def _chu(loi, duong, x):
    if not isinstance(x, str) or not x.strip():
        loi.append(f"{duong}: phải là chữ, không rỗng")
    elif re.search(r"\d", x):
        loi.append(f"{duong}: lời kể không được có chữ số")


def kiem_noi_dung(kb, nd):
    """Danh sách lỗi của lời kể `nd` so với cấu trúc `kb` (đã hợp lệ). Rỗng là ổn."""
    if not isinstance(nd, dict) or not isinstance(nd.get("nut"), dict):
        return ["lời kể phải có 'ten' và 'nut' (từ điển lời kể theo id nút)"]
    loi = []
    _chu(loi, "ten", nd.get("ten"))
    for i in sorted(set(nd["nut"]) - set(kb["nut"])):
        loi.append(f"nut.{i}: có lời kể nhưng kịch bản không có nút này")
    for i, n in kb["nut"].items():
        d, x = f"nut.{i}", nd["nut"].get(i)
        if not isinstance(x, dict):
            loi.append(f"{d}: thiếu lời kể")
            continue
        _chu(loi, f"{d}.loi_ke", x.get("loi_ke"))
        for k in next((v for t, v in KHOA_CHU.items() if t in n), ()):
            _chu(loi, f"{d}.{k}", x.get(k))
        if "lua_chon" in n:
            nhan = x.get("nhan")
            if not isinstance(nhan, dict):
                loi.append(f"{d}.nhan: phải là từ điển {{ma_lua_chon: nhãn}}")
                continue
            for c in n["lua_chon"]:
                _chu(loi, f"{d}.nhan.{c['ma']}", nhan.get(c["ma"]))
            for m in sorted(set(nhan) - {c["ma"] for c in n["lua_chon"]}):
                loi.append(f"{d}.nhan.{m}: nút không có lựa chọn này")
    return loi


def kiem_dia_diem(kb):
    """Luật riêng của tệp dia_diem_*: nút thất bại, trận boss, tên kết quả."""
    loi, nut = [], kb["nut"]
    tb = nut.get(kb.get("nut_that_bai"))
    if not tb or tb.get("ket_thuc") != "that_bai":
        loi.append("nut_that_bai: phải trỏ tới một nút có ket_thuc là that_bai")
    elif not any(h["loai"] == "thuong" and h["so"] > 0 for h in tb.get("hieu_ung") or []):
        loi.append("nut_that_bai: phải có hiệu ứng thuong dương (thua thì bị thương)")
    if not any(n.get("dau", {}).get("boss") for n in nut.values()):
        loi.append("phải có ít nhất một nút dau có \"boss\": true")
    for i, n in nut.items():
        if "ket_thuc" in n and n["ket_thuc"] not in ("dai_thanh_cong", "thanh_cong", "that_bai"):
            loi.append(f"nut.{i}.ket_thuc: chỉ dùng dai_thanh_cong, thanh_cong, that_bai")
    return loi


def _ma_vat_pham(kb):
    """Mã vật phẩm mà hiệu ứng trong kịch bản sẽ phát."""
    for n in kb["nut"].values():
        hs = (n.get("hieu_ung") or []) + [h for c in n.get("lua_chon", []) for h in c.get("hieu_ung") or []]
        yield from (h["ma"] for h in hs if h["loai"] == "vat_pham")


def _doc_json(duong_dan):
    """(dữ liệu, lỗi, rỗng). Tệp không có hay chỉ có khoảng trắng thì rỗng."""
    try:
        tho = Path(duong_dan).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return None, [], True
    except OSError as e:
        return None, [f"không đọc được ({e.strerror or e})"], False
    if not tho.strip():
        return None, [], True
    try:
        return json.loads(tho), [], False
    except ValueError as e:
        return None, [f"JSON hỏng ({e})"], False


def nap(thu_cau_truc=THU_MUC_CAU_TRUC, thu_noi_dung=THU_MUC_NOI_DUNG, ma_vat_pham=None):
    """Trả về ({ma: {"kb": cấu trúc, "nd": lời kể}}, danh sách lỗi). Kịch bản lỗi không có trong kết quả.

    `ma_vat_pham`: tập mã vật phẩm hợp lệ; có truyền thì hiệu ứng `vat_pham` phát mã lạ bị báo lỗi."""
    ds, loi = {}, []
    thu_cau_truc, thu_noi_dung = Path(thu_cau_truc), Path(thu_noi_dung)
    for tep in sorted(thu_cau_truc.glob("*.json")) if thu_cau_truc.is_dir() else []:
        ma = tep.stem
        goc = f"kich_ban/{tep.name}"
        if not MA.fullmatch(ma):
            loi.append(f"{goc}: tên tệp chỉ được gồm a-z, 0-9, gạch dưới")
            continue
        kb, l, rong = _doc_json(tep)
        if rong:
            continue
        l = l or kich_ban.kiem_tra(kb)
        if not l and ma.startswith("dia_diem_"):
            l = kiem_dia_diem(kb)
        if not l and ma_vat_pham is not None:
            l = [f"hiệu ứng vat_pham phát mã '{m}' không có trong data/noi_dung/vat_pham/"
                 for m in sorted(set(_ma_vat_pham(kb)) - set(ma_vat_pham))]
        if l:
            loi += [f"{goc}: {x}" for x in l]
            continue
        nd, l, rong = _doc_json(thu_noi_dung / tep.name)
        if rong and not l:
            l = ["thiếu tệp lời kể hoặc tệp còn trống (data/noi_dung/kich_ban/)"]
        l = l or kiem_noi_dung(kb, nd)
        if l:
            loi += [f"noi_dung/{goc}: {x}" for x in l]
            continue
        ds[ma] = {"kb": kb, "nd": nd}
    return ds, loi


def doc_tat_ca(thu_cau_truc=THU_MUC_CAU_TRUC, thu_noi_dung=THU_MUC_NOI_DUNG, ma_vat_pham=None):
    """Như `nap` nhưng có lỗi thì ném LoiChiSo (web không khởi động, báo rõ chỗ sai)."""
    ds, loi = nap(thu_cau_truc, thu_noi_dung, ma_vat_pham)
    if loi:
        raise cau_hinh.LoiChiSo("Kịch bản có lỗi:\n- " + "\n- ".join(loi))
    return ds
