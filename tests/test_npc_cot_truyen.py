import json
import random

import pytest

from app import create_app
from game import cau_hinh, combat, tong_mon as tm, the_gioi as tg
from models import ChienDau, Character, KeThu, KichBanDangChay, TienTrinhTheGioi, TongMon, db
from tests.test_the_gioi import BAC, KB, TG, TM, dat, lay, loi_ke
from tests.test_thanh_tu import vao_va_di_het

NOI1 = {"phan_dien": "vu_cong_duong", "dong_minh": "khu_tap_dich"}
CH1 = [{"ma": "a", "ten": "Triệu", "vai": "phan_dien", "loi": {"gap_lan_dau": "x1", "sau_thang_chuc": "x2"}},
       {"ma": "b", "ten": "Lâm", "vai": "dong_minh", "loi": {"gap_lan_dau": "y1", "sau_thang_chuc": "y2"}}]
MOI = [{"ma": "c", "ten": "Ngoại Phản", "vai": "phan_dien", "chuong": 2, "chuc_danh": "Chấp sự",
        "loi": {"gap_lan_dau": "z1", "sau_thang_chuc": "z2"}},
       {"ma": "d", "ten": "Nội Hữu", "vai": "dong_minh", "chuong": 3, "loi": {"gap_lan_dau": "w1", "sau_thang_chuc": "w2"}}]


def ten_loi(ds):
    return [(x["ten"], x["loi"]) for x in ds]


def test_npc_chuong_1_giu_nguyen_hanh_vi():
    assert ten_loi(tm.npc_hien("vu_cong_duong", "tap_dich", CH1, NOI1, MOI)) == [("Triệu", "x1")]
    assert ten_loi(tm.npc_hien("vu_cong_duong", "ngoai_mon", CH1, NOI1, MOI)) == [("Triệu", "x2")]
    assert tm.npc_hien("ngoai_mon", "tap_dich", CH1, NOI1, MOI) == []


def test_npc_chuong_2_den_4_hien_theo_bac_va_doi_loi():
    assert tm.npc_hien("ngoai_mon", "tap_dich", CH1, NOI1, MOI) == []
    assert ten_loi(tm.npc_hien("ngoai_mon", "ngoai_mon", CH1, NOI1, MOI)) == [("Ngoại Phản", "z1")]
    assert ten_loi(tm.npc_hien("ngoai_mon", "noi_mon", CH1, NOI1, MOI)) == [("Ngoại Phản", "z2")]
    assert tm.npc_hien("noi_mon", "ngoai_mon", CH1, NOI1, MOI) == []
    assert ten_loi(tm.npc_hien("noi_mon", "noi_mon", CH1, NOI1, MOI)) == [("Nội Hữu", "w1")]


def test_npc_da_gap_va_phan_dien_chuong():
    assert tm.npc_da_gap("tap_dich", CH1, NOI1, MOI) == {"a", "b"}
    assert tm.npc_da_gap("noi_mon", CH1, NOI1, MOI) == {"a", "b", "c", "d"}
    assert tm.phan_dien_chuong(MOI, 2)["ten"] == "Ngoại Phản"
    assert tm.phan_dien_chuong(MOI, 3) is None


@pytest.mark.parametrize("noi_dung, mong", [("", []), ("{hong", []), ('{"a": 1}', []),
                                            ('[{"ten": "A"}, {"x": 1}, 5]', [{"ten": "A"}])])
def test_load_npc_chiu_loi(tmp_path, noi_dung, mong):
    (tmp_path / "npc.json").write_text(noi_dung, encoding="utf-8")
    assert tm.load_npc(tmp_path) == mong
    assert tm.load_npc(tmp_path / "khong_co") == []


def test_cot_truyen_mo_ba_loai_va_bo_cai_da_xem():
    ds = {"cot_truyen_01": {"loai": "thang_nguoi", "gia_tri": "Triệu", "noi": "ngoai_mon"},
          "cot_truyen_02": {"loai": "thang_so", "gia_tri": 3, "noi": "ngoai_mon"},
          "cot_truyen_03": {"loai": "gap_npc", "gia_tri": "c", "noi": "ngoai_mon"}}
    assert tg.cot_truyen_mo(ds, {}, [], set()) == []
    assert tg.cot_truyen_mo(ds, {"Triệu": 1}, [], {"c"}) == ["cot_truyen_01", "cot_truyen_03"]
    assert tg.cot_truyen_mo(ds, {"A": 2, "B": 1}, ["cot_truyen_03"], {"c"}) == ["cot_truyen_02"]
    assert tg.cot_truyen_mo(None, {"A": 9}, [], set()) == []


def test_kiem_tra_cau_hinh_cot_truyen_va_tai_xuat():
    tot = {"cot_truyen": {"cot_truyen_01": {"loai": "thang_so", "gia_tri": 2, "noi": "ngoai_mon"},
                          "cot_truyen_02": {"loai": "gap_npc", "gia_tri": "c", "noi": "noi_mon"}},
           "tai_xuat": {"them_tang": 2}}
    assert cau_hinh._loi_the_gioi(TG) == []
    assert cau_hinh._loi_the_gioi({**TG, **tot}) == []
    xau = {"cot_truyen": {"cot_truyen_01": {"loai": "bay", "gia_tri": 2, "noi": "x"},
                          "cot_truyen_02": {"loai": "thang_so", "gia_tri": 0, "noi": "x"},
                          "cot_truyen_03": {"loai": "gap_npc", "gia_tri": "", "noi": ""},
                          "sai_ma": {"loai": "gap_npc", "gia_tri": "c", "noi": "x"}},
           "tai_xuat": {"them_tang": -1}}
    loi = cau_hinh._loi_the_gioi({**TG, **xau})
    assert len(loi) == 6, loi
    assert cau_hinh._loi_the_gioi({**TG, "cot_truyen": []}) != []


@pytest.fixture
def app(tmp_path, monkeypatch):
    for ten in ("ct", "nd"):
        (tmp_path / ten).mkdir()
    for ma in ("cot_truyen_01", "khao_hach_noi_mon"):
        (tmp_path / "ct" / f"{ma}.json").write_text(json.dumps(KB), encoding="utf-8")
        (tmp_path / "nd" / f"{ma}.json").write_text(json.dumps({**loi_ke(KB), "ten": "Chuyện Thử"}), encoding="utf-8")
    (tmp_path / "npc.json").write_text(json.dumps(MOI), encoding="utf-8")
    (tmp_path / "chuong_1.json").write_text(json.dumps({"npc": CH1}), encoding="utf-8")
    tm2 = {**TM, "bac": {**TM["bac"], "noi_mon": BAC}, "khao_hach": {"noi_mon": {"kich_ban": "khao_hach_noi_mon"}}}
    tg2 = {**TG, "cot_truyen": {"cot_truyen_01": {"loai": "thang_so", "gia_tri": 1, "noi": "ngoai_mon"}},
           "tai_xuat": {"them_tang": 2}}
    monkeypatch.setattr(tm, "load", lambda: tm2)
    monkeypatch.setattr(tg, "load", lambda: tg2)
    a = create_app(f"sqlite:///{tmp_path / 't.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                   thu_muc_tong_mon=tmp_path, thu_muc_kich_ban=(tmp_path / "ct", tmp_path / "nd"), rng=random.Random(1))
    dat(a, Character, level=19)
    dat(a, ChienDau, luot=5)
    dat(a, TongMon, chuc_vi="ngoai_mon")
    return a


def trang(app, duong="/ban-do/ngoai-mon"):
    return app.test_client().get(duong).get_data(as_text=True)


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_npc_chuong_2_hien_tren_ban_do(app):
    assert "Ngoại Phản" in trang(app) and "z1" in trang(app)
    dat(app, TongMon, chuc_vi="noi_mon")
    assert "z2" in trang(app)


def test_cot_truyen_hien_khi_du_dieu_kien_va_chi_xem_mot_lan(app, monkeypatch):
    assert "Chuyện Thử" not in trang(app)
    dat(app, TienTrinhTheGioi, da_thang={"A": 1})
    assert "Chuyện Thử" in trang(app)
    assert "Chuyện Thử" not in trang(app, "/ban-do/noi-mon")
    d, _ = vao_va_di_het(app, monkeypatch, "/ban-do/cot-truyen/cot_truyen_01", [True] * 6)
    assert d["xong"] and "cot_truyen_01" in lay(app, TienTrinhTheGioi, "da_lay")
    assert "Chuyện Thử" not in trang(app)
    app.test_client().post("/ban-do/cot-truyen/cot_truyen_01")
    with app.app_context():
        assert KichBanDangChay.query.filter_by(xong=False).count() == 0


def test_cot_truyen_khong_vao_duoc_khi_chua_du_dieu_kien_hoac_dang_thuong(app):
    c = app.test_client()
    assert c.post("/ban-do/cot-truyen/khong_co").status_code == 404
    c.post("/ban-do/cot-truyen/cot_truyen_01")  # chưa thắng ai
    dat(app, TienTrinhTheGioi, da_thang={"A": 1})
    dat(app, ChienDau, duong_thuong=3)
    c.post("/ban-do/cot-truyen/cot_truyen_01")
    with app.app_context():
        assert KichBanDangChay.query.count() == 0


def chay_khao_hach(app, monkeypatch):
    monkeypatch.setattr(combat, "dau_tap", lambda *a, **k: (True, {}))
    c = app.test_client()
    with app.app_context():
        luot = app.mo_kich_ban("khao_hach_noi_mon")
    d = c.get(f"/kich-ban/{luot}").get_json()
    while not d["xong"]:
        d = c.post(f"/kich-ban/{luot}/chon", data={"chon": "di"}).get_json()


def test_phan_dien_thanh_ke_thu_cu_sau_khao_hach(app, monkeypatch):
    chay_khao_hach(app, monkeypatch)
    with app.app_context():
        ke = KeThu.query.one()
        assert (ke.ten, ke.level) == ("Ngoại Phản", 21) and ke.he in ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")


def test_khong_co_tai_xuat_thi_khong_co_ke_thu(app, monkeypatch):
    monkeypatch.setattr(tg, "load", lambda: TG)
    chay_khao_hach(app, monkeypatch)
    with app.app_context():
        assert KeThu.query.count() == 0


def test_ke_thu_day_hoac_trung_ten_thi_bo_qua(app, monkeypatch):
    with app.app_context():
        db.session.add(KeThu(ten="Ngoại Phản", he="Kim", level=5, bac=0, thang=0))
        db.session.commit()
    chay_khao_hach(app, monkeypatch)
    with app.app_context():
        assert KeThu.query.count() == 1


def test_kiem_npc_bat_loi():
    import kiem_tra_tong_mon as k
    day = [{"ma": f"{ch}{v}", "ten": f"T{ch}{v}", "vai": v, "chuong": ch, "chuc_danh": "c", "tinh_cach": "t",
            "xung_ho": "x", "cau_cua_mieng": "q", "dieu_khong_noi": "d", "loi": {"gap_lan_dau": "a", "sau_thang_chuc": "b"}}
           for ch in (2, 3, 4) for v in ("phan_dien", "dong_minh", "dan_duong")]
    assert k.kiem_npc(day) == []
    assert k.kiem_npc(day[:-1]) != []
    assert k.kiem_npc({}) != []
    hong = [dict(x) for x in day]
    hong[0]["loi"] = {"gap_lan_dau": "a"}
    hong[1]["he"] = "Gió"
    hong[2]["ma"] = hong[3]["ma"]
    assert len(k.kiem_npc(hong)) == 3
