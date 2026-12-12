import json
import random

import pytest

from app import create_app
from game import combat, su_kien as sk, the_gioi as tg, tong_mon as tm
from models import ChienDau, Character, CongPhapSoHuu, TienTrinhSuKien, TienTrinhTheGioi, TongMon, VatPhamSoHuu, db

BAC = {"linh_khi": 1.0, "luong": 0, "dan": None, "pham_ban": "Hoàng"}
TM = {"thang_moi_luot": 5, "luot_toi_da": 6, "viec_vat": {"cong_hien": [1, 1]}, "thu_mua_phan_tram": 50,
      "bac": {"tap_dich": BAC, "ngoai_mon": BAC}, "khao_hach": {}}
TG = {
    "nhiem_vu": [{"ten": "Dễ", "chenh_tang": -1, "cong_hien": [20, 20], "linh_thach": [10, 10]}],
    "dien_vo": [{"ten": "Đấu", "chenh_tang": 0, "cong_hien": [5, 5], "danh_tieng": 2}],
    "bao_kho": {"he_so_gia": 0.5, "pham": ["Hoàng"]},
    "tang_kinh": {"he_so_gia": 0.5, "pham": {"ngoai_mon": ["Phàm"], "noi_mon": ["Phàm"]}},
    "dia_diem": {"moc": {"dai_01": 10}, "thuong_phap_bao": "Địa"},
}
DAI = [{"ma": "dai_01", "ten": "Di Tích Thử", "mo_ta": "Mở.",
        "bien_the": [{"loai": "boss", "chuong_ngai": "Chắn.", "thanh_cong": "Được.", "that_bai": "Trượt."}]}]


@pytest.fixture
def app(tmp_path, monkeypatch):
    (tmp_path / "dai.json").write_text(json.dumps(DAI), encoding="utf-8")
    monkeypatch.setattr(tm, "load", lambda: TM)
    monkeypatch.setattr(tg, "load", lambda: TG)
    return create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                      thu_muc_tong_mon=tmp_path, rng=random.Random(1))


def dat(app, model, **gia_tri):
    with app.app_context():
        for k, v in gia_tri.items():
            setattr(db.session.get(model, 1), k, v)
        db.session.commit()


def lay(app, model, ten):
    with app.app_context():
        return getattr(db.session.get(model, 1), ten)


def post(app, duong, **data):
    return app.test_client().post(duong, data=data)


def test_tap_dich_chua_vao_duoc(app):
    assert post(app, "/ban-do/nhiem-vu", chon="0").status_code == 404
    assert post(app, "/ban-do/bao-kho/x").status_code == 404


@pytest.mark.parametrize("thang", [True, False])
def test_nhiem_vu_va_dien_vo(app, monkeypatch, thang):
    monkeypatch.setattr(combat, "danh", lambda *a, **k: thang)
    dat(app, TongMon, chuc_vi="ngoai_mon", luot=2)
    assert "Nhiệm Vụ Đường" in app.test_client().get("/ban-do/ngoai-mon").get_data(as_text=True)
    post(app, "/ban-do/nhiem-vu", chon="0")
    assert lay(app, TongMon, "cong_hien_kha_dung") == (20 if thang else 0)
    assert bool(lay(app, ChienDau, "duong_thuong")) is not thang
    post(app, "/ban-do/dien-vo", chon="0")
    assert lay(app, TienTrinhTheGioi, "danh_tieng") == (2 if thang else 0)
    assert lay(app, TongMon, "luot") == 0
    assert sum(lay(app, TienTrinhTheGioi, "da_thang").values()) == (2 if thang else 0)


def test_bao_kho_tru_kha_dung_khong_tru_tich_luy(app):
    dat(app, TongMon, chuc_vi="noi_mon", cong_hien_tich_luy=500, cong_hien_kha_dung=100)
    post(app, "/ban-do/bao-kho/dan_kim_sang_hoang")  # mã không có thì 404, không trừ
    with app.app_context():
        from game import vat_pham as vp
        ma = next(m for m, x in vp.load()[0].items() if x["pham"] == "Hoàng" and x["kieu"] == "phu")
    post(app, f"/ban-do/bao-kho/{ma}")
    assert lay(app, TongMon, "cong_hien_kha_dung") == 85 and lay(app, TongMon, "cong_hien_tich_luy") == 500
    with app.app_context():
        assert db.session.get(VatPhamSoHuu, ma).so_luong == 1


def test_dia_diem_truot_thi_con_lay_duoc_thi_mat(app, monkeypatch):
    c = app.test_client()
    assert "Di Tích Thử" not in c.get("/ban-do").get_data(as_text=True)
    dat(app, Character, level=10)
    dat(app, ChienDau, luot=3)
    assert "Di Tích Thử" in c.get("/ban-do").get_data(as_text=True)
    assert "Xông vào" in c.get("/ban-do/dia-diem/dai_01").get_data(as_text=True)
    monkeypatch.setattr(app.rng, "random", lambda: 0.99)
    post(app, "/ban-do/dia-diem/dai_01", chon="xong")
    assert "Di Tích Thử" in c.get("/ban-do").get_data(as_text=True)
    monkeypatch.setattr(app.rng, "random", lambda: 0.0)
    assert "Nhận pháp bảo" in post(app, "/ban-do/dia-diem/dai_01", chon="xong").get_data(as_text=True)
    assert lay(app, TienTrinhTheGioi, "da_lay") == ["dai_01"] and lay(app, ChienDau, "luot") == 1
    assert "Di Tích Thử" not in c.get("/ban-do").get_data(as_text=True)


def test_chuyen_da_lay_cu(tmp_path):
    uri = f"sqlite:///{tmp_path / 'cu.db'}"
    a = create_app(uri, thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    with a.app_context():
        db.session.delete(db.session.get(TienTrinhTheGioi, 1))
        db.session.get(TienTrinhSuKien, 1).da_lay = ["dai_02"]
        db.session.commit()
    b = create_app(uri, thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    assert lay(b, TienTrinhTheGioi, "da_lay") == ["dai_02"]
