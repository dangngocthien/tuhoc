import random

import pytest
from markupsafe import escape

from game import combat, vat_pham as vp
from tests.test_app import client  # noqa: F401
from models import VatPhamSoHuu, db
from tests.test_combat import nv


def test_noi_dung_hop_le():
    ds, loi = vp.load()
    assert loi == 0 and len(ds) == 100


def test_khac_he_con_mot_nua():
    mon = [{"he": "Kim", "buff": {"cong": 8}}, {"he": "Vô", "buff": {"cong": 4}}]
    assert vp.buff_phap_bao(mon, {"he": ["Kim"]}) == {"cong": 12}
    assert vp.buff_phap_bao(mon, {"he": ["Hỏa"]}) == {"cong": 8}


def test_phu_giup_thang_nhieu_hon():
    goc = combat.ti_le_thang(nv(), nv())
    for loai in ("tang_cong", "loi_kich", "ho_thuan", "hoi_xuan", "phan_chan"):
        assert combat.ti_le_thang(vp.ap_phu(nv(), {"loai": loai, "pham": "Địa"}), nv()) > goc, loai


def test_phu_ne_va_chi_mang_cong_thang_diem_phan_tram():
    ta = nv()  # ne 3, ti_le_chi_mang 5, st_chi_mang 150
    for loai, ma in (("tang_ne", "ne"), ("tang_chi_mang", "ti_le_chi_mang"), ("tang_st_chi_mang", "st_chi_mang")):
        phu = {"loai": loai, "pham": "Địa"}
        moi = vp.ap_phu(ta, phu)
        assert moi[ma] == ta[ma] + vp.phan_tram(phu), loai
        assert {k: v for k, v in moi.items() if k != ma} == {k: v for k, v in ta.items() if k != ma}, loai


def test_phu_tang_chi_so_khac_van_nhan():
    moi = vp.ap_phu(nv(), {"loai": "tang_cong", "pham": "Địa"})
    assert moi["cong"] == pytest.approx(nv()["cong"] * (1 + vp.phan_tram({"loai": "tang_cong", "pham": "Địa"}) / 100))


def test_roi_do_theo_canh_gioi():
    ds, rng = vp.load()[0], random.Random(1)
    roi = [vp.roi(ds, "thu_linh", 1, rng) for _ in range(50)]
    assert {m["pham"] for m in roi if m} == {"Hoàng"}


def test_dia_pham_khong_ban(client):  # noqa: F811
    assert "không bán" in client.post("/tu-tien/vat-pham/pb_kim_dia/mua").get_data(as_text=True)


def test_hieu_ung_phu_cung_kieu_chi_so_cong_phap():
    assert vp.hieu_ung({"loai": "tang_ne", "pham": "Địa"}) == "Né +40%"
    assert vp.hieu_ung({"loai": "tang_toc", "pham": "Phàm"}) == "Tốc đánh +10%"
    assert vp.hieu_ung({"loai": "tang_st_chi_mang", "pham": "Huyền"}) == "Sát thương chí mạng +28%"


def test_moi_phu_that_deu_co_hieu_ung_kem_dung_so():
    ds = vp.load()[0]
    phu = [m for m in ds.values() if m["kieu"] == "phu"]
    assert phu and all(m["hieu_ung"] for m in phu)
    for m in phu:
        assert f"{vp.phan_tram(m)}%" in m["hieu_ung"], m["ma"]
    assert all("hieu_ung" not in m for m in ds.values() if m["kieu"] == "phap_bao")


def test_phuong_thi_va_kho_do_hien_hieu_ung_phu(client):  # noqa: F811
    html = client.get("/tu-tien/phuong-thi?loai=phu&pham=Phàm").get_data(as_text=True)
    assert "Né +10%" in html and "Đầu trận gây sát thương bằng 8% khí huyết" in html
    with client.app.app_context():
        db.session.add(VatPhamSoHuu(ma="phu_tang_ne_dia", so_luong=1))
        db.session.commit()
    assert "Né +40%" in client.get("/tu-tien/kho-do?loai=phu").get_data(as_text=True)


def chi_so_duoi_gioi_thieu(html, m, chu):
    """Trong thẻ của món m, dòng chỉ số `chu` nằm sau lời giới thiệu (giống thẻ công pháp)."""
    dau = html.index(escape(m["ten"]))
    return html.index(escape(m["mo_ta"]), dau) < html.index(chu, dau)


def test_chi_so_nam_duoi_loi_gioi_thieu_o_phap_bao_va_phu(client):  # noqa: F811
    ds = vp.load()[0]
    phu, phap_bao = ds["phu_tang_ne_pham"], next(m for m in ds.values() if m["kieu"] == "phap_bao" and m["pham"] == "Phàm")
    chu_buff = ", ".join(f"{vp.TEN_CHI_SO[k]} +{v}%" for k, v in phap_bao["buff"].items())
    html = client.get("/tu-tien/phuong-thi?loai=phu&pham=Phàm").get_data(as_text=True)
    assert chi_so_duoi_gioi_thieu(html, phu, "Né +10%")
    html = client.get("/tu-tien/phuong-thi?loai=phap_bao&pham=Phàm&he=tat_ca").get_data(as_text=True)
    assert chi_so_duoi_gioi_thieu(html, phap_bao, chu_buff)
    with client.app.app_context():
        db.session.add_all([VatPhamSoHuu(ma=phu["ma"], so_luong=1), VatPhamSoHuu(ma=phap_bao["ma"], so_luong=1)])
        db.session.commit()
    assert chi_so_duoi_gioi_thieu(client.get("/tu-tien/kho-do?loai=phu").get_data(as_text=True), phu, "Né +10%")
    assert chi_so_duoi_gioi_thieu(client.get("/tu-tien/kho-do?loai=phap_bao").get_data(as_text=True), phap_bao, chu_buff)
