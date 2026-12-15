import json
import random

import pytest

from app import create_app
from game import chi_so, cong_phap as cph, linh_can as lc
from models import CongPhapSoHuu, HoSo, db


def muc(ma, he="Kim", pham="Phàm", phai="tu_luyen", he_so=1.5, gia=30, buff=None):
    return {"ma": ma, "ten": f"Công {ma}", "he": he, "pham": pham, "phai": phai,
            "he_so": he_so, "gia": gia, "buff": buff or {"cong": 10}, "mo_ta": "thử"}


@pytest.fixture
def client(tmp_path):
    (tmp_path / "pham.json").write_text(json.dumps(
        [muc("kim_a"), muc("hoa_a", he="Hỏa"), muc("vo_a", he="Vô", he_so=1.2)]), encoding="utf-8")
    (tmp_path / "hoang.json").write_text(json.dumps(
        [muc("kim_b", pham="Hoàng", he_so=5, gia=150)]), encoding="utf-8")
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    with app.test_client() as c:
        c.app = app
        yield c


def dat(client, **gia_tri):
    with client.app.app_context():
        h = db.session.get(HoSo, 1)
        for k, v in gia_tri.items():
            setattr(h, k, v)
        db.session.commit()


def ho_so(client, truong):
    with client.app.app_context():
        return getattr(db.session.get(HoSo, 1), truong)


KIM = {"sao": 4, "ten": "Đơn linh căn", "he": ["Kim"], "he_so": 1.2}


def test_ti_le_va_so_he_khi_quay():
    roots = lc.load_roots()
    assert sum(b["ti_le"] for b in roots["bac"]) == 100
    rng = random.Random(1)
    ket_qua = [lc.quay(roots, rng) for _ in range(20000)]
    for bac in roots["bac"]:
        cung = [k for k in ket_qua if k["sao"] == bac["sao"]]
        assert abs(len(cung) / 200 - bac["ti_le"]) < 1.5
        assert all(len(set(k["he"])) == bac["so_he"] for k in cung)


def test_quay_lan_dau_mien_phi_va_nhan_luon(client):
    client.post("/tu-tien/linh-can/quay")
    assert ho_so(client, "linh_can") and ho_so(client, "linh_can_cho") is None


def test_quay_lai_ton_linh_thach_va_co_the_bo(client):
    dat(client, linh_can=KIM, so_lan_quay=1, linh_thach=25)
    client.post("/tu-tien/linh-can/quay")
    assert ho_so(client, "linh_thach") == 15 and ho_so(client, "linh_can_cho")
    # đang chờ chọn thì không quay tiếp được
    client.post("/tu-tien/linh-can/quay")
    assert ho_so(client, "linh_thach") == 15
    client.post("/tu-tien/linh-can/chon", data={"nhan": "0"})
    assert ho_so(client, "linh_can") == KIM and ho_so(client, "linh_can_cho") is None


def test_het_linh_thach_khong_quay_duoc(client):
    dat(client, linh_can=KIM, so_lan_quay=1, linh_thach=9)
    assert "Không đủ" in client.post("/tu-tien/linh-can/quay").get_data(as_text=True)
    assert ho_so(client, "linh_thach") == 9


def test_mua_va_tu_cong_phap_hop_he_tang_linh_luc(client):
    dat(client, linh_can=KIM, so_lan_quay=1, linh_thach=40)
    client.post("/tu-tien/cong-phap/kim_a/mua")
    client.post("/tu-tien/cong-phap/kim_a/tu")
    assert ho_so(client, "linh_thach") == 10
    client.post("/tasks", data={"title": "x", "difficulty": "5"})
    client.post("/tasks/1/done")
    assert "+90 linh lực" in client.post("/tu-tien/hap-thu").get_data(as_text=True)  # 50 × 1.2 × 1.5


def test_khac_he_va_thieu_canh_gioi_bi_chan(client):
    dat(client, linh_can=KIM, linh_thach=999)
    assert "Khác hệ" in client.post("/tu-tien/cong-phap/hoa_a/mua").get_data(as_text=True)
    assert "Trúc Cơ" in client.post("/tu-tien/cong-phap/kim_b/mua").get_data(as_text=True)
    with client.app.app_context():
        assert CongPhapSoHuu.query.count() == 0
    assert ho_so(client, "linh_thach") == 999


def test_chua_co_linh_can_chi_tu_duoc_vo_he(client):
    dat(client, linh_thach=99)
    client.post("/tu-tien/cong-phap/kim_a/mua")
    client.post("/tu-tien/cong-phap/vo_a/mua")
    with client.app.app_context():
        assert [c.ma for c in CongPhapSoHuu.query.all()] == ["vo_a"]


def test_chi_so_cong_thien_ve_va_buff():
    stats = chi_so.load_stats()
    tron = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(stats, 1, 0)}
    co = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(stats, 1, 0, KIM, {"buff": {"cong": 10}})}
    assert tron["cong"] == 10 and co["cong"] == 13 and co["thu"] == tron["thu"]


def test_noi_dung_sai_bi_bo_qua_khong_sap_trang(client, tmp_path):
    (tmp_path / "huyen.json").write_text("{hỏng", encoding="utf-8")
    (tmp_path / "dia.json").write_text(
        "```json\n" + json.dumps([muc("ok", pham="Địa"), {"ma": "thieu"}, muc("kim_a")]) + "\n```", encoding="utf-8")
    ds, loi = cph.load_cong_phap(tmp_path)
    assert "ok" in ds and len(loi) == 3
    assert client.get("/tu-tien").status_code == 200


def test_tep_trong_van_chay(tmp_path):
    for ten in cph.TEP:
        (tmp_path / ten).write_text("", encoding="utf-8")
    assert cph.load_cong_phap(tmp_path) == ({}, [])


TRANG = ["/tu-tien", "/tu-tien/dao-than", "/tu-tien/linh-can", "/tu-tien/cong-phap", "/tu-tien/phuong-thi"]


def test_moi_trang_mo_duoc_ca_trang_va_theo_tab(client):
    for duong_dan in TRANG:
        ca_trang = client.get(duong_dan).get_data(as_text=True)
        ruot = client.get(duong_dan, headers={"HX-Request": "true"}).get_data(as_text=True)
        assert "<!doctype html>" in ca_trang and "<!doctype html>" not in ruot
        assert 'aria-current="page"' in ruot
        assert ("Luyện Khí" in ruot) == (duong_dan in ("/tu-tien", "/tu-tien/dao-than"))  # tu vi chỉ ở Động Phủ, Đạo Thân


def test_so_lieu_chi_hien_o_trang_can(client):
    assert "so-lieu" in client.get("/tu-tien").get_data(as_text=True)
    assert "so-lieu" in client.get("/tu-tien/kho-do").get_data(as_text=True)
    assert "so-lieu" not in client.get("/tu-tien/cai-dat").get_data(as_text=True)


def test_phuong_thi_loc_theo_pham_va_he(client):
    dat(client, linh_can=KIM, linh_thach=99)
    hop = client.get("/tu-tien/phuong-thi?loai=cong_phap").get_data(as_text=True)
    assert "Công kim_a" in hop and "Công vo_a" in hop and "Công hoa_a" not in hop
    assert "Công hoa_a" in client.get("/tu-tien/phuong-thi?loai=cong_phap&he=Hỏa").get_data(as_text=True)
    assert "Công kim_b" in client.get("/tu-tien/phuong-thi?loai=cong_phap&pham=Hoàng").get_data(as_text=True)
    # mua xong vẫn giữ bộ lọc đang xem
    html = client.post("/tu-tien/cong-phap/kim_a/mua?pham=Phàm&he=tat_ca&loai=cong_phap").get_data(as_text=True)
    assert "Đã lĩnh ngộ" in html and "Công hoa_a" in html
    assert "Công kim_a" in client.get("/tu-tien/cong-phap").get_data(as_text=True)


def test_quay_muoi_chon_mot_hoac_bo_het(client):
    client.post("/tu-tien/linh-can/quay", data={"so": "10"})
    assert ho_so(client, "so_lan_quay") == 0
    client.post("/tu-tien/linh-can/quay")
    cu = ho_so(client, "linh_can")
    dat(client, linh_thach=99)
    client.post("/tu-tien/linh-can/quay", data={"so": "10"})
    assert ho_so(client, "linh_can_cho") is None and ho_so(client, "linh_thach") == 99
    dat(client, linh_thach=250)
    client.post("/tu-tien/linh-can/quay", data={"so": "10"})
    ds = ho_so(client, "linh_can_cho")
    assert len(ds) == 10 and ho_so(client, "linh_thach") == 150
    client.post("/tu-tien/linh-can/chon", data={"nhan": "1", "vi_tri": "10"})
    assert ho_so(client, "linh_can") == cu and ho_so(client, "linh_can_cho")
    client.post("/tu-tien/linh-can/chon", data={"nhan": "1", "vi_tri": "3"})
    assert ho_so(client, "linh_can") == ds[3] and ho_so(client, "linh_can_cho") is None
    client.post("/tu-tien/linh-can/quay", data={"so": "10"})
    client.post("/tu-tien/linh-can/chon", data={"nhan": "0"})
    assert ho_so(client, "linh_can") == ds[3] and ho_so(client, "linh_can_cho") is None
