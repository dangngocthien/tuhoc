import json

import pytest

from game import cau_hinh, kich_ban_nap as knap

CT = {"nut_dau": "mo", "nut": {
    "mo": {"lua_chon": [{"ma": "tien", "den": "gac"}, {"ma": "lui", "den": "ket_lui"}]},
    "gac": {"dau": {"tran": [0], "thang": "ket_thang", "thua": "ket_thua"}},
    "ket_thang": {"hieu_ung": [{"loai": "linh_thach", "so": 50}, {"loai": "vat_pham", "ma": "pb_kim_pham"},
                               {"loai": "cong_hien", "so": 5}, {"loai": "tu_vi", "so": 10}],
                  "ket_thuc": "thanh_cong"},
    "ket_thua": {"hieu_ung": [{"loai": "thuong", "so": 3}], "ket_thuc": "that_bai"},
    "ket_lui": {"ket_thuc": "lui"},
}}

ND = {"ten": "Hang thử", "nut": {
    "mo": {"loi_ke": "Cửa hang mở ra.", "nhan": {"tien": "Tiến vào", "lui": "Rút lui"}},
    "gac": {"loi_ke": "Một con thú chắn đường.", "thang": "Ngươi hạ được nó.", "thua": "Ngươi bị đánh lui."},
    "ket_thang": {"loi_ke": "Ngươi nhặt được bảo vật."},
    "ket_thua": {"loi_ke": "Ngươi thoát ra, mang thương."},
    "ket_lui": {"loi_ke": "Ngươi quay về."},
}}


def dat(tmp_path, ct=CT, nd=ND, ma="hang_thu"):
    (tmp_path / "ct").mkdir(exist_ok=True)
    (tmp_path / "nd").mkdir(exist_ok=True)
    if ct is not None:
        (tmp_path / "ct" / f"{ma}.json").write_text(ct if isinstance(ct, str) else json.dumps(ct), encoding="utf-8")
    if nd is not None:
        (tmp_path / "nd" / f"{ma}.json").write_text(nd if isinstance(nd, str) else json.dumps(nd), encoding="utf-8")
    return tmp_path / "ct", tmp_path / "nd"


def nap(tmp_path, **kw):
    ct, nd = dat(tmp_path, **kw)
    return knap.nap(ct, nd, ma_vat_pham={"pb_kim_pham"})


def test_nap_dung(tmp_path):
    ds, loi = nap(tmp_path)
    assert loi == [] and set(ds) == {"hang_thu"}
    assert ds["hang_thu"]["nd"]["ten"] == "Hang thử"


def test_thu_muc_khong_co_thi_khong_loi(tmp_path):
    assert knap.nap(tmp_path / "khong_co", tmp_path / "khong_co") == ({}, [])


def test_tep_cau_truc_trong_thi_bo_qua(tmp_path):
    assert nap(tmp_path, ct="  \n", nd=None) == ({}, [])


def test_thieu_hoac_trong_loi_ke(tmp_path):
    ds, loi = nap(tmp_path, nd=None)
    assert not ds and any("thiếu tệp lời kể" in x for x in loi)
    assert nap(tmp_path, nd="")[1] != []


def test_json_hong(tmp_path):
    assert any("JSON hỏng" in x for x in nap(tmp_path, ct="{xin chao")[1])
    assert any("JSON hỏng" in x for x in nap(tmp_path, nd="[")[1])


def test_cau_truc_sai_bi_bat(tmp_path):
    ct = json.loads(json.dumps(CT))
    ct["nut"]["mo"]["lua_chon"][0]["den"] = "khong_co"
    ds, loi = nap(tmp_path, ct=ct)
    assert not ds and any("không tồn tại" in x for x in loi)


@pytest.mark.parametrize("sua, mong", [
    (lambda n: n["nut"]["gac"].pop("thua"), "gac.thua"),
    (lambda n: n["nut"]["mo"]["nhan"].pop("lui"), "mo.nhan.lui"),
    (lambda n: n["nut"]["mo"]["nhan"].update(la="Thừa"), "mo.nhan.la"),
    (lambda n: n["nut"].pop("ket_lui"), "ket_lui: thiếu lời kể"),
    (lambda n: n["nut"].update(ma_la={"loi_ke": "Thừa."}), "ma_la"),
    (lambda n: n["nut"]["mo"].update(loi_ke="Có 3 con thú."), "chữ số"),
    (lambda n: n["nut"]["mo"].update(loi_ke="  "), "mo.loi_ke"),
    (lambda n: n.update(ten=""), "ten"),
])
def test_loi_ke_sai_bi_bat(tmp_path, sua, mong):
    nd = json.loads(json.dumps(ND))
    sua(nd)
    ds, loi = nap(tmp_path, nd=nd)
    assert not ds and any(mong in x for x in loi), loi


def test_ma_vat_pham_la_bi_bat(tmp_path):
    ct, nd = dat(tmp_path)
    assert knap.nap(ct, nd, ma_vat_pham={"khac"})[1] != []
    assert knap.nap(ct, nd)[1] == []   # không truyền tập mã thì không kiểm


def test_ten_tep_sai(tmp_path):
    ds, loi = nap(tmp_path, ma="Hang Thu")
    assert not ds and any("tên tệp" in x for x in loi)


def test_doc_tat_ca_nem_loi(tmp_path):
    ct, nd = dat(tmp_path, nd=None)
    with pytest.raises(cau_hinh.LoiChiSo):
        knap.doc_tat_ca(ct, nd)


def test_du_lieu_that_cua_repo_hop_le():
    from game import vat_pham
    assert knap.nap(ma_vat_pham=set(vat_pham.load()[0]))[1] == []
