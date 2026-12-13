import copy
import random

import pytest
from markupsafe import escape

from game import combat, tong_mon as tm, vat_pham as vp
from tests.test_app import client  # noqa: F401
from models import VatPhamSoHuu, db
from tests.test_combat import nv
from tests.test_tong_mon import CFG


def test_noi_dung_hop_le():
    ds, loi = vp.load()
    assert loi == 0 and len(ds) == 135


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


def test_dia_pham_khong_roi_o_lich_luyen():
    ds, rng = vp.load()[0], random.Random(1)
    for canh_gioi in (3, 5, 8):  # từ cảnh giới 3 trở lên trước đây rơi Địa
        pham = {m["pham"] for m in (vp.roi(ds, "thu_linh", canh_gioi, rng) for _ in range(300)) if m}
        assert pham == {"Huyền"}, canh_gioi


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
        if m["loai"] not in vp.LOAI_KHONG_SO:  # phù hộ mệnh không có số
            assert f"{vp.phan_tram(m)}%" in m["hieu_ung"], m["ma"]
    assert all("hieu_ung" not in m for m in ds.values() if m["kieu"] == "phap_bao")


def test_phuong_thi_va_kho_do_hien_hieu_ung_phu(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG))  # Phường Thị chỉ mở khi có số liệu tông môn
    html = client.get("/ban-do/phuong-thi?loai=phu&pham=Phàm").get_data(as_text=True)
    assert "Né +10%" in html and "Đầu trận gây sát thương bằng 8% khí huyết" in html
    with client.app.app_context():
        db.session.add(VatPhamSoHuu(ma="phu_tang_ne_dia", so_luong=1))
        db.session.commit()
    assert "Né +40%" in client.get("/tu-tien/kho-do?loai=phu").get_data(as_text=True)


def chi_so_duoi_gioi_thieu(html, m, chu):
    """Trong thẻ của món m, dòng chỉ số `chu` nằm sau lời giới thiệu (giống thẻ công pháp)."""
    dau = html.index(escape(m["ten"]))
    return html.index(escape(m["mo_ta"]), dau) < html.index(chu, dau)


def test_chi_so_nam_duoi_loi_gioi_thieu_o_phap_bao_va_phu(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG))  # Phường Thị chỉ mở khi có số liệu tông môn
    ds = vp.load()[0]
    phu, phap_bao = ds["phu_tang_ne_pham"], next(m for m in ds.values() if m["kieu"] == "phap_bao" and m["pham"] == "Phàm")
    chu_buff = ", ".join(f"{vp.TEN_CHI_SO[k]} +{v}%" for k, v in phap_bao["buff"].items())
    html = client.get("/ban-do/phuong-thi?loai=phu&pham=Phàm").get_data(as_text=True)
    assert chi_so_duoi_gioi_thieu(html, phu, "Né +10%")
    html = client.get("/tu-tien/phuong-thi?loai=phap_bao&pham=Phàm&he=tat_ca").get_data(as_text=True)
    assert chi_so_duoi_gioi_thieu(html, phap_bao, chu_buff)
    with client.app.app_context():
        db.session.add_all([VatPhamSoHuu(ma=phu["ma"], so_luong=1), VatPhamSoHuu(ma=phap_bao["ma"], so_luong=1)])
        db.session.commit()
    assert chi_so_duoi_gioi_thieu(client.get("/tu-tien/kho-do?loai=phu").get_data(as_text=True), phu, "Né +10%")
    assert chi_so_duoi_gioi_thieu(client.get("/tu-tien/kho-do?loai=phap_bao").get_data(as_text=True), phap_bao, chu_buff)


# ---------- Trận pháp và đan dược ----------

def mua(client, ma, linh_thach=1000):  # noqa: F811
    from models import HoSo
    with client.app.app_context():
        db.session.get(HoSo, 1).linh_thach = linh_thach
        db.session.commit()
    return client.post(f"/tu-tien/vat-pham/{ma}/mua").get_data(as_text=True)


def test_he_so_tran_hop_he_khac_he_het_han_va_nua_chung():
    tran = {"he": "Kim", "phan_tram": 20}
    kim, hoa = {"he": ["Kim"]}, {"he": ["Hỏa"]}
    assert vp.he_so_tran(tran, kim, 10, 30) == pytest.approx(1.2)
    assert vp.he_so_tran(tran, hoa, 10, 30) == pytest.approx(1.1)  # khác hệ còn một nửa
    assert vp.he_so_tran({**tran, "he": "Vô"}, hoa, 10, 30) == pytest.approx(1.2)
    assert vp.he_so_tran(tran, kim, 10, 5) == pytest.approx(1.1)   # chỉ nửa số tháng còn trong hạn
    assert vp.he_so_tran(tran, kim, 10, 0) == 1.0 and vp.he_so_tran(None, kim, 10, 30) == 1.0


def test_vo_he_tran_yeu_hon_tran_dung_he():
    ds = vp.load()[0]
    assert ds["tran_vo_pham"]["phan_tram"] < ds["tran_kim_pham"]["phan_tram"]
    assert ds["tran_kim_dia"]["gia"] == vp.GIA["tran_phap"][3]


def test_dan_dia_chua_khoi_hoan_toan_dan_thuong_giam_so_thang():
    ds = vp.load()[0]
    assert ds["dan_kim_sang_pham"]["giam_thang"] == 3
    assert ds["dan_nhuc_cot_dia"]["giam_thang"] >= vp.TOI_DA_DUONG_THUONG


def test_roi_ra_du_bon_loai():
    ds, rng = vp.load()[0], random.Random(1)
    roi = {m["kieu"] for m in (vp.roi(ds, "thu_linh", 0, rng) for _ in range(600)) if m}
    assert roi == {"phap_bao", "phu", "dan_duoc", "tran_phap"}


def test_mua_dat_tran_va_hap_thu_tang_linh_luc(client):  # noqa: F811
    from models import Task, TranPhap
    assert "Đã mua" in mua(client, "tran_vo_pham")
    assert "Đã bố trí" in client.post("/tu-tien/vat-pham/tran_vo_pham/dung").get_data(as_text=True)
    with client.app.app_context():
        t = db.session.get(TranPhap, 1)
        assert t.ma == "tran_vo_pham" and t.thang_con == 24
        assert VatPhamSoHuu.query.count() == 0  # đặt xong là dùng hết một món
    mua(client, "tran_vo_pham")
    assert "đã có trận pháp" in client.post("/tu-tien/vat-pham/tran_vo_pham/dung").get_data(as_text=True)
    with client.app.app_context():
        db.session.add(Task(title="Học", difficulty=3, done=True))
        db.session.commit()
    html = client.get("/tu-tien").get_data(as_text=True)
    assert "trận pháp ×1.06" in html and ">32<" in html  # 30 × 1.06 = 31.8 → 32
    client.post("/tu-tien/hap-thu")
    with client.app.app_context():
        assert db.session.get(TranPhap, 1).thang_con == 21


def test_tran_het_han_theo_thang_tu_luyen(client):  # noqa: F811
    from models import Task, TranPhap
    with client.app.app_context():
        db.session.get(TranPhap, 1).ma, db.session.get(TranPhap, 1).thang_con = "tran_vo_pham", 2
        db.session.add(Task(title="Học", difficulty=3, done=True))
        db.session.commit()
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert "Trận pháp đã hết hạn" in html
    with client.app.app_context():
        t = db.session.get(TranPhap, 1)
        assert t.ma is None and t.thang_con == 0


def test_dung_dan_giam_duong_thuong_va_het_thi_mat_mon(client):  # noqa: F811
    from models import ChienDau
    mua(client, "dan_kim_sang_pham")
    assert "Không có vết thương" in client.post("/tu-tien/vat-pham/dan_kim_sang_pham/dung").get_data(as_text=True)
    with client.app.app_context():
        db.session.get(ChienDau, 1).duong_thuong = 10
        db.session.commit()
    assert "Còn 7 tháng" in client.post("/tu-tien/vat-pham/dan_kim_sang_pham/dung").get_data(as_text=True)
    with client.app.app_context():
        assert db.session.get(ChienDau, 1).duong_thuong == 7
        assert VatPhamSoHuu.query.count() == 0
    assert "chưa có" in client.post("/tu-tien/vat-pham/dan_kim_sang_pham/dung").get_data(as_text=True)


def test_dan_dia_chua_lanh_han_va_khong_ban(client):  # noqa: F811
    from models import ChienDau
    assert "không bán" in client.post("/tu-tien/vat-pham/dan_nhuc_cot_dia/mua").get_data(as_text=True)
    with client.app.app_context():
        db.session.add(VatPhamSoHuu(ma="dan_nhuc_cot_dia", so_luong=1))
        db.session.get(ChienDau, 1).duong_thuong = 24
        db.session.commit()
    assert "lành hẳn" in client.post("/tu-tien/vat-pham/dan_nhuc_cot_dia/dung").get_data(as_text=True)


def test_tran_va_dan_khong_trang_bi_duoc(client):  # noqa: F811
    assert client.post("/tu-tien/vat-pham/tran_vo_pham/deo").status_code == 404
    assert client.post("/tu-tien/vat-pham/dan_kim_sang_pham/thao").status_code == 404
    assert client.post("/tu-tien/vat-pham/phu_tang_cong_pham/dung").status_code == 404


def test_phuong_thi_va_kho_do_hien_tran_va_dan(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG))  # Phường Thị chỉ mở khi có số liệu tông môn
    html = client.get("/tu-tien/phuong-thi?loai=tran_phap&pham=Phàm&he=tat_ca").get_data(as_text=True)
    assert "Linh lực hấp thụ +10% trong 24 tháng tu luyện" in html and "Trận Pháp" in html
    html = client.get("/ban-do/phuong-thi?loai=dan_duoc&pham=Phàm").get_data(as_text=True)
    assert "Giảm 3 tháng dưỡng thương" in html
    mua(client, "dan_hoi_xuan_pham")
    assert "Dùng" in client.get("/tu-tien/kho-do?loai=dan_duoc").get_data(as_text=True)
