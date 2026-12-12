import copy
import json
import random

import pytest

from app import create_app
from game import bi_canh as bc, combat, tong_mon as tm
from models import ChienDau, Character, CongBiCanh, KichBanDangChay, Task, TongMon, db
from tests.test_kich_ban_nap import CT, ND

CFG = {"chu_ky": 5, "ti_le_xuat_hien": 100, "ti_le_lon": 0, "ton_tai": 1, "toi_da_cong": 3}
BI_CANH = "bi_canh_thuong_luyen_khi_01"
KHAO = "khao_hach_noi_mon"


def tao(tmp_path, monkeypatch, ct=CT, nd=ND):
    ct_dir, nd_dir = tmp_path / "ct", tmp_path / "nd"
    for d, x in ((ct_dir, ct), (nd_dir, nd)):
        d.mkdir(exist_ok=True)
        for ma in (BI_CANH, KHAO):
            (d / f"{ma}.json").write_text(json.dumps(x), encoding="utf-8")
    monkeypatch.setattr(bc, "load", lambda: dict(CFG))
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                     thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(ct_dir, nd_dir), rng=random.Random(1))
    return app, app.test_client()


def hap_thu(app, c, *do_kho):
    with app.app_context():
        db.session.add_all([Task(title="Học", difficulty=d, done=True) for d in do_kho])
        db.session.commit()
    return c.post("/tu-tien/hap-thu").get_data(as_text=True)


def cong(app):
    with app.app_context():
        return [(x.id, x.ma, x.thang_het) for x in CongBiCanh.query.all()]


def dang_chay(app):
    with app.app_context():
        return [x.ma for x in KichBanDangChay.query.filter_by(xong=False)]


def test_ma_canh_gioi():
    assert bc.ma_canh_gioi("Luyện Khí") == "luyen_khi"
    assert bc.ma_canh_gioi("Đại Thừa") == "dai_thua"


def test_cong_mo_roi_dong_o_lan_hap_thu_sau(tmp_path, monkeypatch):
    app, c = tao(tmp_path, monkeypatch)
    assert "cổng bí cảnh vừa mở" in hap_thu(app, c, 5)
    assert [x[1:] for x in cong(app)] == [(BI_CANH, 6)]
    assert "còn 1 tháng" in c.get("/ban-do").get_data(as_text=True)
    hap_thu(app, c, 1)
    assert cong(app) == []


def test_vao_cong_ton_luot_va_mo_kich_ban(tmp_path, monkeypatch):
    app, c = tao(tmp_path, monkeypatch)
    hap_thu(app, c, 5)
    ma_cong = cong(app)[0][0]
    with app.app_context():
        db.session.get(ChienDau, 1).luot = 0
        db.session.commit()
    assert "Chưa có lượt" in c.post(f"/ban-do/bi-canh/{ma_cong}").get_data(as_text=True)
    with app.app_context():
        db.session.get(ChienDau, 1).luot = 2
        db.session.commit()
    c.post(f"/ban-do/bi-canh/{ma_cong}")
    assert dang_chay(app) == [BI_CANH] and cong(app) == []
    with app.app_context():
        assert db.session.get(ChienDau, 1).luot == 1
    assert "đã đóng" in c.post(f"/ban-do/bi-canh/{ma_cong}").get_data(as_text=True)


@pytest.mark.parametrize("ket_qua, chuc_vi", [("dat", "noi_mon"), ("truot", "ngoai_mon")])
def test_khao_hach_noi_mon_tu_mo_va_thang_chuc(tmp_path, monkeypatch, ket_qua, chuc_vi):
    bac = {"linh_khi": 1.0, "luong": 0, "dan": None, "pham_ban": "Hoàng"}
    cfg = {"thang_moi_luot": 5, "luot_toi_da": 6, "viec_vat": {"cong_hien": [1, 1]}, "thu_mua_phan_tram": 50,
           "bac": {"tap_dich": bac, "ngoai_mon": bac},
           "khao_hach": {"noi_mon": {"chu_ky": 36, "level": 9, "cong_hien": 0, "kich_ban": KHAO}}}
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(cfg))
    ct = {"nut_dau": "a", "nut": {"a": {"lua_chon": [{"ma": "di", "den": "b"}]}, "b": {"ket_thuc": ket_qua}}}
    nd = {"ten": "Thi", "nut": {"a": {"loi_ke": "Mở.", "nhan": {"di": "Đi"}}, "b": {"loi_ke": "Hết."}}}
    app, c = tao(tmp_path, monkeypatch, ct, nd)
    monkeypatch.setattr(bc, "load", lambda: None)
    with app.app_context():
        db.session.get(TongMon, 1).chuc_vi = "ngoai_mon"
        db.session.get(Character, 1).level = 9
        db.session.commit()
    hap_thu(app, c, *[5] * 7)
    assert dang_chay(app) == []  # 35 tháng, chưa tới kỳ
    assert 'data-id="1"' in hap_thu(app, c, 1)
    assert dang_chay(app) == [KHAO]
    c.post("/kich-ban/1/chon", data={"chon": "di"})
    with app.app_context():
        assert db.session.get(TongMon, 1).chuc_vi == chuc_vi
