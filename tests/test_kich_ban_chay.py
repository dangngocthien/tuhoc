import json
import random

import pytest

from app import create_app
from game import combat
from models import ChienDau, Character, HoSo, KichBanDangChay, TongMon, VatPhamSoHuu, db
from tests.test_kich_ban_nap import CT, ND, dat


def tao_app(tmp_path, ct=CT, nd=ND):
    (tmp_path / "kb").mkdir(exist_ok=True)
    thu = dat(tmp_path / "kb", ct=ct, nd=nd)
    return create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                      thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=thu, rng=random.Random(1))


@pytest.fixture
def app(tmp_path):
    return tao_app(tmp_path)


def mo(app, ma="hang_thu"):
    with app.app_context():
        return app.mo_kich_ban(ma)


def lay(app, model, ten):
    with app.app_context():
        return getattr(db.session.get(model, 1), ten)


def thang(monkeypatch, ket_qua):
    monkeypatch.setattr(combat, "danh", lambda *a, **k: ket_qua)


def test_mo_chay_toi_nut_chon_dau_tien(app):
    luot = mo(app)
    r = app.test_client().get(f"/kich-ban/{luot}").get_json()
    assert r["loi_ke"] == ["Cửa hang mở ra."] and not r["xong"] and r["ten"] == "Hang thử"
    assert r["lua_chon"] == [{"ma": "tien", "nhan": "Tiến vào"}, {"ma": "lui", "nhan": "Rút lui"}]


def test_chon_thang_ap_hieu_ung_trong_mot_lan(app, monkeypatch):
    thang(monkeypatch, True)
    luot, c = mo(app), app.test_client()
    r = c.post(f"/kich-ban/{luot}/chon", data={"chon": "tien"}).get_json()
    assert r["xong"] and r["ket_qua"] == "thanh_cong" and r["lua_chon"] == []
    assert r["loi_ke"] == ["Một con thú chắn đường.", "Ngươi hạ được nó.", "Ngươi nhặt được bảo vật."]
    assert "+50 linh thạch" in r["thay_doi"] and "+5 cống hiến" in r["thay_doi"] and "+10 tu vi" in r["thay_doi"]
    assert lay(app, HoSo, "linh_thach") == 50
    assert lay(app, TongMon, "cong_hien_tich_luy") == 5 and lay(app, TongMon, "cong_hien_kha_dung") == 5
    with app.app_context():
        assert db.session.get(VatPhamSoHuu, "pb_kim_pham").so_luong == 1
        assert db.session.get(Character, 1).tu_vi == 10
    assert lay(app, ChienDau, "duong_thuong") == 0


def test_thua_cong_thuong_vao_duong_thuong_khi_ket_thuc(app, monkeypatch):
    thang(monkeypatch, False)
    luot = mo(app)
    r = app.test_client().post(f"/kich-ban/{luot}/chon", data={"chon": "tien"}).get_json()
    assert r["ket_qua"] == "that_bai"
    assert lay(app, ChienDau, "duong_thuong") == 3 and lay(app, HoSo, "linh_thach") == 0


def test_lua_chon_sai_hoac_da_xong_thi_400_va_khong_doi_gi(app):
    luot, c = mo(app), app.test_client()
    assert c.post(f"/kich-ban/{luot}/chon", data={"chon": "khong_co"}).status_code == 400
    assert c.post(f"/kich-ban/{luot}/chon", data={}).status_code == 400
    with app.app_context():
        assert db.session.get(KichBanDangChay, luot).state["nut"] == "mo"
    assert c.post(f"/kich-ban/{luot}/chon", data={"chon": "lui"}).get_json()["ket_qua"] == "lui"
    assert c.post(f"/kich-ban/{luot}/chon", data={"chon": "lui"}).status_code == 400


def test_luot_khong_co_thi_404(app):
    assert app.test_client().get("/kich-ban/999").status_code == 404
    assert app.test_client().post("/kich-ban/999/chon", data={"chon": "tien"}).status_code == 404


def test_ma_kich_ban_la_thi_ne_loi(app):
    with app.app_context(), pytest.raises(KeyError):
        app.mo_kich_ban("khong_co")


def test_dong_trang_roi_vao_lai_van_dung_nut(tmp_path, monkeypatch):
    app = tao_app(tmp_path)
    luot = mo(app)
    # khởi động lại web: app mới, cùng database
    app2 = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                      thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(tmp_path / "kb" / "ct", tmp_path / "kb" / "nd"))
    r = app2.test_client().get(f"/kich-ban/{luot}").get_json()
    assert r["loi_ke"] == ["Cửa hang mở ra."] and len(r["lua_chon"]) == 2


def test_kich_ban_bi_xoa_sau_khi_luu_thi_404(tmp_path):
    app = tao_app(tmp_path)
    luot = mo(app)
    (tmp_path / "kb" / "ct" / "hang_thu.json").write_text("", encoding="utf-8")
    app2 = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                      thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(tmp_path / "kb" / "ct", tmp_path / "kb" / "nd"))
    assert app2.test_client().get(f"/kich-ban/{luot}").status_code == 404


def test_khoi_dong_bao_loi_khi_kich_ban_sai(tmp_path):
    ct = json.loads(json.dumps(CT))
    ct["nut"]["ket_thang"]["hieu_ung"][1]["ma"] = "vat_pham_la"
    with pytest.raises(Exception, match="vat_pham_la"):
        tao_app(tmp_path, ct=ct)


def test_trang_tu_tien_bao_popup_khi_co_luot_dang_do(app):
    c = app.test_client()
    assert 'id="kich-ban-cho" data-id=""' in c.get("/tu-tien").get_data(as_text=True)
    luot = mo(app)
    for duong in ("/tu-tien", "/ban-do"):
        assert f'id="kich-ban-cho" data-id="{luot}"' in c.get(duong).get_data(as_text=True)
    c.post(f"/kich-ban/{luot}/chon", data={"chon": "lui"})   # xong thì không bật lại popup
    assert 'id="kich-ban-cho" data-id=""' in c.get("/tu-tien").get_data(as_text=True)


def test_trang_nap_script_popup(app):
    c = app.test_client()
    assert "kich_ban.js" in c.get("/tu-tien").get_data(as_text=True)
    assert c.get("/static/kich_ban.js").status_code == 200
