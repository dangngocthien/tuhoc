import json
import random

import pytest

from app import create_app
from game import combat, kich_ban_nap as knap, su_kien as sk, the_gioi as tg, tong_mon as tm
from models import ChienDau, Character, ChoDiaDiem, CongPhapSoHuu, HoSo, KichBanDangChay, TienTrinhSuKien, TienTrinhTheGioi, TongMon, VatPhamSoHuu, db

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


def test_canh_ngoai_mon_va_bang_nhiem_vu(app):
    dat(app, TongMon, chuc_vi="ngoai_mon", luot=2)
    tong_quan = app.test_client().get("/ban-do/ngoai-mon").get_data(as_text=True)
    assert tong_quan.count("canh-vung") >= 3 and "ngoai_mon.webp" in tong_quan
    assert "canh-hud" in tong_quan and "nv-popup" not in tong_quan and 'class="grid"' not in tong_quan
    nv = app.test_client().get("/ban-do/ngoai-mon?muc=nhiem_vu").get_data(as_text=True)
    assert "data-mo-bang" in nv and "bang_nhiem_vu.webp" in nv and nv.count("data-nv-ct=") >= 1
    assert "canh-hud" in nv and "Nhận (1 lượt)" in nv and "<strong>" not in nv  # lời thoại NPC không hiện trên màn hình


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


KB = {"nut_dau": "vao", "nut_that_bai": "thua_han", "nut": {
    "vao": {"lua_chon": [{"ma": "di", "den": "quai"}]},
    "quai": {"dau": {"tran": [0], "thang": "boss", "thua": "bi_thuong"}},
    "bi_thuong": {"lua_chon": [{"ma": "di", "den": "boss"}]},
    "boss": {"dau": {"tran": [2], "thang": "duoc", "thua": "thua_han"}, },
    "duoc": {"ket_thuc": "thanh_cong"},
    "thua_han": {"hieu_ung": [{"loai": "thuong", "so": 3}], "ket_thuc": "that_bai"}}}
KB["nut"]["boss"]["dau"]["boss"] = True


def loi_ke(kb):
    nut = {}
    for i, n in kb["nut"].items():
        nut[i] = {"loi_ke": "Kể.", "thang": "Thắng.", "thua": "Thua.",
                  "nhan": {c["ma"]: "Đi" for c in n.get("lua_chon", [])}}
    return {"ten": "Di Tích Thử", "nut": nut}


@pytest.fixture
def app_kb(tmp_path, monkeypatch):
    for ten, x in (("ct", KB), ("nd", loi_ke(KB))):
        (tmp_path / ten).mkdir()
        (tmp_path / ten / "dia_diem_dai_01.json").write_text(json.dumps(x), encoding="utf-8")
    (tmp_path / "dai.json").write_text(json.dumps(DAI), encoding="utf-8")
    monkeypatch.setattr(tm, "load", lambda: TM)
    monkeypatch.setattr(tg, "load", lambda: TG)
    a = create_app(f"sqlite:///{tmp_path / 'kb.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                   thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(tmp_path / "ct", tmp_path / "nd"),
                   rng=random.Random(1))
    dat(a, Character, level=15)
    dat(a, ChienDau, luot=3)
    return a


def di_het(app, monkeypatch, ket_qua_tran):
    """Vào địa điểm và bấm lựa chọn tới hết; trả về (dữ liệu cuối, tầng các địch đã đánh)."""
    tran, tang = iter(ket_qua_tran), []

    def gia(ta, stats, level, *a):
        tang.append(level)
        return next(tran), {}
    monkeypatch.setattr(combat, "dau_tap", gia)
    c = app.test_client()
    c.post("/ban-do/dia-diem/dai_01")
    with app.app_context():
        luot = KichBanDangChay.query.filter_by(xong=False).one().id
    d = c.get(f"/kich-ban/{luot}").get_json()
    while not d["xong"]:
        d = c.post(f"/kich-ban/{luot}/chon", data={"chon": "di"}).get_json()
    return d, tang


def test_thang_thi_mat_han_dich_theo_moc(app_kb, monkeypatch):
    d, tang = di_het(app_kb, monkeypatch, [False, True])  # thua một trận thường vẫn đi tiếp
    assert d["ket_qua"] == "thanh_cong" and tang == [10, 12]  # theo mốc 10, không theo tầng 15
    assert any("Nhận pháp bảo" in x for x in d["thay_doi"])
    assert lay(app_kb, TienTrinhTheGioi, "da_lay") == ["dai_01"] and lay(app_kb, ChienDau, "luot") == 2


@pytest.mark.parametrize("tran", [[True, False], [False, False]])
def test_that_bai_thi_an_roi_hien_lai(app_kb, monkeypatch, tran):
    c = app_kb.test_client()
    assert "Di Tích Thử" in c.get("/ban-do").get_data(as_text=True)
    d, _ = di_het(app_kb, monkeypatch, tran)
    assert d["ket_qua"] == "that_bai" and lay(app_kb, ChienDau, "duong_thuong") == 3
    with app_kb.app_context():
        den = db.session.get(ChoDiaDiem, "dai_01").thang_hien_lai
    assert 1 <= den - lay(app_kb, HoSo, "thang_tu_luyen") <= 24
    dat(app_kb, HoSo, thang_tu_luyen=den - 1)
    assert "Di Tích Thử" not in c.get("/ban-do").get_data(as_text=True)
    dat(app_kb, HoSo, thang_tu_luyen=den)
    assert "Di Tích Thử" in c.get("/ban-do").get_data(as_text=True)
    assert lay(app_kb, TienTrinhTheGioi, "da_lay") == []


def test_kiem_tra_luat_dia_diem():
    assert knap.kiem_dia_diem(KB) == []
    hong = json.loads(json.dumps(KB))
    del hong["nut_that_bai"], hong["nut"]["boss"]["dau"]["boss"]
    assert len(knap.kiem_dia_diem(hong)) == 2


def test_chuyen_da_lay_cu(tmp_path):
    uri = f"sqlite:///{tmp_path / 'cu.db'}"
    a = create_app(uri, thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    with a.app_context():
        db.session.delete(db.session.get(TienTrinhTheGioi, 1))
        db.session.get(TienTrinhSuKien, 1).da_lay = ["dai_02"]
        db.session.commit()
    b = create_app(uri, thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    assert lay(b, TienTrinhTheGioi, "da_lay") == ["dai_02"]


def test_canh_dien_vo_doi_thu_boc_truoc(app):
    dat(app, TongMon, chuc_vi="ngoai_mon", luot=2)
    a = app.test_client().get("/ban-do/ngoai-mon?muc=dien_vo").get_data(as_text=True)
    b = app.test_client().get("/ban-do/ngoai-mon?muc=dien_vo").get_data(as_text=True)
    assert "dien_vo_truong.webp" in a and "dv-popup" in a and "data-dv-ct=" in a and "doi_thu_" in a
    assert a.count("data-dv-ct=") == b.count("data-dv-ct=") and a == b  # cùng trạng thái thì cùng đối thủ


def test_chon_dong_mon_theo_tang():
    from game import the_gioi as tg
    ds = [{"ma": f"m{i}", "ten": f"Ten {i}", "level": i, "vu_khi": "kiem", "he": "Kim"} for i in range(1, 21)]
    ra = tg.chon_dong_mon(ds, 10, [-2, 0, 2], 0, {}, "k", 81)
    assert len({x["ma"] for x in ra}) == 3 and all(abs(x["level_hien"] - (10 + c)) <= 2 for x, c in zip(ra, [-2, 0, 2]))
    assert ra == tg.chon_dong_mon(ds, 10, [-2, 0, 2], 0, {}, "k", 81)  # cùng khóa, cùng người
    assert tg.chon_dong_mon(ds[:2], 10, [-2, 0, 2], 0, {}, "k", 81) is None  # thiếu người thì dùng tên chung
    # tư chất: tháng tu luyện làm đồng môn lên tầng
    assert tg.level_dong_mon({"level": 5, "tu_chat": "kha"}, 28, {"kha": {"thang_moi_tang": 14}}, 81) == 7


def test_load_dong_mon_bo_muc_sai(tmp_path):
    from game import tong_mon as tm
    (tmp_path / "dong_mon.json").write_text('[{"ma":"a","ten":"A","he":"Kim","vu_khi":"kiem","level":3},{"ma":"b","ten":"B","he":"Xấu","vu_khi":"kiem","level":3}]', encoding="utf-8")
    assert [x["ma"] for x in tm.load_dong_mon(tmp_path)] == ["a"]
    assert tm.load_dong_mon(tmp_path / "khong_co") == []


def test_nhat_ky_tran_khong_doi_ket_qua():
    import random

    from game import combat
    ta = {"khi_huyet": 300, "cong": 30, "thu": 10, "toc_danh": 110, "ne": 15, "ti_le_chi_mang": 25,
          "st_chi_mang": 150, "he": "Hỏa", "hoi_xuan": 20, "ho_thuan": 10, "loi_kich": 5}
    for seed in range(30):
        dich = {**ta, "he": "Kim", "hoi_xuan": 0}
        nk = []
        r1, r2 = random.Random(seed), random.Random(seed)
        thang = combat.danh(ta, dich, r1, nk)
        assert thang == combat.danh(ta, dich, r2) and r1.random() == r2.random()
        assert nk[0]["loai"] == "bat_dau" and nk[0]["dich"] == 95
        assert all(0 <= d["ta"] <= 100 and 0 <= d["dich"] <= 100 for d in nk)
        assert (nk[-1]["ta"] >= nk[-1]["dich"]) if thang else (nk[-1]["ta"] <= nk[-1]["dich"])
