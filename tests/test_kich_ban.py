import random

import pytest

from game import kich_ban as kb

NC = {"level": 5, "linh_thach": 100}


def kich_ban():
    return {"nut_dau": "mo", "nut": {
        "mo": {"hieu_ung": [{"loai": "co", "ten": "vao"}], "lua_chon": [
            {"ma": "xong_ngay", "den": "ket_tot"},
            {"ma": "can_tien", "dieu_kien": {"linh_thach_min": 500}, "den": "ket_tot"},
            {"ma": "liều", "hieu_ung": [{"loai": "linh_thach", "so": -10}], "den": "gac"},
            {"ma": "may_rui", "den": [{"ti_le": 30, "den": "ket_xau"}, {"ti_le": 70, "den": "ket_tot"}]},
        ]},
        "gac": {"dau": {"tran": [0, 1], "thang": "ho", "thua": "thuong_nang"}},
        "thuong_nang": {"hieu_ung": [{"loai": "thuong", "so": 2}], "lua_chon": [
            {"ma": "bo_chay", "den": "ket_xau"}]},
        "ho": {"kiem_tra": {"dieu_kien": {"co": ["vao"], "thuong_max": 0}, "dung": "kho", "sai": "ket_xau"}},
        "kho": {"hieu_ung": [{"loai": "vat_pham", "ma": "dan"}, {"loai": "cong_hien", "so": 5}],
                "ket_thuc": "dai_thanh_cong"},
        "ket_tot": {"ket_thuc": "thanh_cong"},
        "ket_xau": {"ket_thuc": "that_bai"},
    }}


def chay(state, chon, dau=lambda c: True, rng=None):
    return kb.chay(kich_ban(), state, chon, NC, dau, rng or random.Random(1))


def test_kich_ban_mau_hop_le():
    assert kb.kiem_tra(kich_ban()) == []


def test_bat_dau_dung_o_nut_lua_chon_va_ap_hieu_ung_co():
    r = chay(kb.bat_dau(), None)
    assert not r["xong"] and r["state"]["nut"] == "mo" and r["state"]["co"] == ["vao"]
    assert kb.lua_chon_hien(kich_ban(), r["state"], NC) == ["xong_ngay", "liều", "may_rui"]  # can_tien bị ẩn


def test_chon_ket_thuc_va_khong_sua_state_cu():
    s0 = chay(kb.bat_dau(), None)["state"]
    r = chay(s0, "xong_ngay")
    assert r["xong"] and r["ket_qua"] == "thanh_cong" and r["state"]["buoc"] == 1
    assert s0["nut"] == "mo" and s0["buoc"] == 0


def test_lua_chon_sai_hoac_chua_du_dieu_kien_tra_none():
    s0 = chay(kb.bat_dau(), None)["state"]
    assert chay(s0, "khong_co") is None
    assert chay(s0, "can_tien") is None


def test_dau_nhieu_tran_thang_chay_tiep_qua_kiem_tra_den_ket_thuc():
    s0 = chay(kb.bat_dau(), None)["state"]
    goi = []
    r = chay(s0, "liều", dau=lambda c: goi.append(c) or True)
    assert goi == [0, 1]
    assert r["xong"] and r["ket_qua"] == "dai_thanh_cong"
    assert r["hieu_ung"] == [{"loai": "linh_thach", "so": -10}, {"loai": "vat_pham", "ma": "dan"},
                             {"loai": "cong_hien", "so": 5}]
    assert [n["nut"] for n in r["nhat_ky"]] == ["mo", "gac", "ho", "kho"]


def test_thua_tran_dau_dung_ngay_va_nhay_sang_nhanh_thua_co_thuong():
    s0 = chay(kb.bat_dau(), None)["state"]
    goi = []
    r = chay(s0, "liều", dau=lambda c: goi.append(c) or False)
    assert goi == [0]   # thua trận đầu là dừng, không đánh trận hai
    assert not r["xong"] and r["state"]["nut"] == "thuong_nang" and r["state"]["thuong"] == 2
    r2 = chay(r["state"], "bo_chay")
    assert r2["xong"] and r2["ket_qua"] == "that_bai"


def test_dieu_kien_thuong_max_chan_nhanh_kiem_tra():
    s0 = chay(kb.bat_dau(), None)["state"]
    s0["thuong"] = 1   # đã bị thương nên kiem_tra (thuong_max 0) rẽ sang sai
    r = chay(s0, "liều")
    assert r["ket_qua"] == "that_bai"


def test_xac_suat_theo_rng():
    s0 = chay(kb.bat_dau(), None)["state"]
    kq = {chay(s0, "may_rui", rng=random.Random(i))["ket_qua"] for i in range(40)}
    assert kq == {"thanh_cong", "that_bai"}


def test_vong_lap_nut_tu_dong_bi_bat_khi_kiem_tra_dulieu():
    k = kich_ban()
    k["nut"]["ho"]["kiem_tra"]["sai"] = "gac"   # gac -> ho -> gac: toàn nút tự động
    k["nut"]["gac"]["dau"]["thua"] = "ho"
    assert any("vòng lặp" in l for l in kb.kiem_tra(k))


@pytest.mark.parametrize("sua, mong", [
    (lambda k: k["nut"]["mo"]["lua_chon"][0].update(den="khong_co"), "không tồn tại"),
    (lambda k: k["nut"]["mo"]["lua_chon"][3].update(den=[{"ti_le": 30, "den": "ket_xau"}]), "bằng 100"),
    (lambda k: k["nut"].update(mo_coi={"ket_thuc": "x"}), "mồ côi"),
    (lambda k: k["nut"].update(cut={"lua_chon": [{"ma": "a", "den": "cut"}]}) or
     k["nut"]["mo"]["lua_chon"].append({"ma": "z", "den": "cut"}), "nút cụt"),
    (lambda k: k["nut"]["ket_tot"].update(lua_chon=[{"ma": "a", "den": "ket_tot"}]), "đúng một"),
    (lambda k: k["nut"]["mo"]["lua_chon"].append({"ma": "xong_ngay", "den": "ket_tot"}), "bị trùng"),
    (lambda k: k["nut"]["mo"].update(hieu_ung=[{"loai": "phep_la"}]), "không có"),
    (lambda k: k["nut"]["mo"]["lua_chon"][1].update(dieu_kien={"ba_dao": 1}), "điều kiện chỉ"),
    (lambda k: k["nut"]["gac"]["dau"].update(tran=[]), "tran"),
])
def test_kiem_tra_bat_loi(sua, mong):
    k = kich_ban()
    sua(k)
    assert any(mong in l for l in kb.kiem_tra(k)), kb.kiem_tra(k)


def test_nut_lua_chon_toan_co_dieu_kien_bi_bao_ket():
    k = kich_ban()
    k["nut"]["mo"]["lua_chon"] = [c for c in k["nut"]["mo"]["lua_chon"] if c.get("dieu_kien")]
    assert any("bị kẹt" in x for x in kb.kiem_tra(k))
