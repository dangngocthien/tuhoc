import json
import random

import pytest

from app import create_app
from game import cau_hinh, combat, tong_mon as tm, the_gioi as tg
from models import ChienDau, Character, ChoDiaDiem, HoSo, KichBanDangChay, TienTrinhTheGioi, TongMon, db
from tests.test_the_gioi import BAC, DAI, KB, TG, TM, dat, lay, loi_ke

THIEN = [{"ma": "thien_01", "ten": "Thiên Cung Thử", "mo_ta": "Mở.",
          "bien_the": [{"loai": "boss", "chuong_ngai": "Chắn.", "thanh_cong": "Được.", "that_bai": "Trượt."}]}]
TG2 = {**TG, "dia_diem": {"moc": {"dai_01": 10, "thien_01": 19, "cam_dia": 30}, "thuong_phap_bao": "Địa"}}
TM2 = {**TM, "bac": {**TM["bac"], "chan_truyen": BAC, "thanh_tu": BAC}}


@pytest.fixture
def app(tmp_path, monkeypatch):
    for ten in ("ct", "nd"):
        (tmp_path / ten).mkdir()
    for ma, ten_kb in (("dia_diem_dai_01", "Di Tích Thử"), ("dia_diem_thien_01", "Thiên Cung Thử"),
                       ("dia_diem_cam_dia", "Cấm Địa Thử")):
        (tmp_path / "ct" / f"{ma}.json").write_text(json.dumps(KB), encoding="utf-8")
        (tmp_path / "nd" / f"{ma}.json").write_text(json.dumps({**loi_ke(KB), "ten": ten_kb}), encoding="utf-8")
    (tmp_path / "dai.json").write_text(json.dumps(DAI), encoding="utf-8")
    (tmp_path / "thien.json").write_text(json.dumps(THIEN), encoding="utf-8")
    monkeypatch.setattr(tm, "load", lambda: TM2)
    monkeypatch.setattr(tg, "load", lambda: TG2)
    a = create_app(f"sqlite:///{tmp_path / 't.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                   thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(tmp_path / "ct", tmp_path / "nd"),
                   rng=random.Random(1))
    dat(a, Character, level=19)
    dat(a, ChienDau, luot=5)
    dat(a, TongMon, chuc_vi="thanh_tu")
    return a


def vao_va_di_het(app, monkeypatch, duong, ket_qua_tran):
    tran, tang = iter(ket_qua_tran), []

    def gia(ta, stats, level, *a):
        tang.append(level)
        return next(tran), {}
    monkeypatch.setattr(combat, "dau_tap", gia)
    c = app.test_client()
    c.post(duong)
    with app.app_context():
        luot = KichBanDangChay.query.filter_by(xong=False).one().id
    d = c.get(f"/kich-ban/{luot}").get_json()
    while not d["xong"]:
        d = c.post(f"/kich-ban/{luot}/chon", data={"chon": "di"}).get_json()
    return d, tang


def test_dia_diem_thien_hien_theo_moc_va_di_duoc(app, monkeypatch):
    c = app.test_client()
    assert "Thiên Cung Thử" in c.get("/ban-do").get_data(as_text=True)
    dat(app, Character, level=18)
    assert "Thiên Cung Thử" not in c.get("/ban-do").get_data(as_text=True)
    dat(app, Character, level=19)
    d, tang = vao_va_di_het(app, monkeypatch, "/ban-do/dia-diem/thien_01", [False, True])
    assert d["ket_qua"] == "thanh_cong" and tang == [19, 21]  # theo mốc 19
    assert lay(app, TienTrinhTheGioi, "da_lay") == ["thien_01"]
    assert "Thiên Cung Thử" not in c.get("/ban-do").get_data(as_text=True)  # lấy rồi thì mất


def test_cam_dia_chi_thanh_tu_moi_thay(app):
    c = app.test_client()
    assert "Cấm Địa Tổ Sư" in c.get("/ban-do/thanh-tu").get_data(as_text=True)
    dat(app, TongMon, chuc_vi="chan_truyen")
    assert "Cấm Địa Tổ Sư" not in c.get("/ban-do/chan-truyen").get_data(as_text=True)
    assert c.post("/ban-do/cam-dia").status_code == 404
    assert lay(app, ChienDau, "luot") == 5


def test_cam_dia_thang_mot_lan_roi_mat(app, monkeypatch):
    d, tang = vao_va_di_het(app, monkeypatch, "/ban-do/cam-dia", [False, True])
    assert d["ket_qua"] == "thanh_cong" and tang == [30, 32]
    assert lay(app, TienTrinhTheGioi, "da_lay") == ["cam_dia"] and lay(app, ChienDau, "luot") == 4
    app.test_client().post("/ban-do/cam-dia")  # đã lấy: không vào nữa, không trừ lượt
    assert lay(app, ChienDau, "luot") == 4


def test_cam_dia_that_bai_an_mot_thoi_gian(app, monkeypatch):
    d, _ = vao_va_di_het(app, monkeypatch, "/ban-do/cam-dia", [False, False])
    assert d["ket_qua"] == "that_bai"
    with app.app_context():
        den = db.session.get(ChoDiaDiem, "cam_dia").thang_hien_lai
    assert 1 <= den - lay(app, HoSo, "thang_tu_luyen") <= 24 and lay(app, TienTrinhTheGioi, "da_lay") == []
    dat(app, ChienDau, duong_thuong=0, luot=5)
    app.test_client().post("/ban-do/cam-dia")  # còn ẩn: không vào được
    assert lay(app, ChienDau, "luot") == 5
    dat(app, HoSo, thang_tu_luyen=den)
    app.test_client().post("/ban-do/cam-dia")
    assert lay(app, ChienDau, "luot") == 4


def test_khao_hach_phai_co_bac_tuong_ung():
    kh = {"chu_ky": 12, "level": 4, "cong_hien": 1, "kich_ban": "x"}
    ok = {**TM, "khao_hach": {"ngoai_mon": kh}}
    assert cau_hinh._loi_tong_mon(ok) == []
    xau = {**TM, "khao_hach": {"ngoai_mon": kh, "thanh_tu": {**kh, "chu_ky": 120}}}
    assert any("thiếu bac.thanh_tu" in x for x in cau_hinh._loi_tong_mon(xau))
