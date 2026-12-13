import copy
import random

import pytest

from app import create_app
from game import cau_hinh, dai_bi as dbi, tong_mon as tm
from models import DaiBiKy, HoSo, Character, KichBanDangChay, Task, TongMon, TienTrinhTheGioi, db
from tests.test_tong_mon import CFG as CFG_TM

CFG = {
    "chu_ky": 10, "so_nguoi": 8,
    "tu_chat": {"tot": {"thang_moi_tang": 10, "dao_dong": 0}},
    "npc": {"a": {"level": 5, "tu_chat": "tot"}, "b": {"level": 6, "tu_chat": "tot"}},
    "vo_danh": {"lech": [0, 0]},
    "tran_npc": {"co_ban": 50, "moi_tang": 10, "toi_thieu": 5, "toi_da": 95},
    "thuong": {"vo_dich": {"cong_hien": 100, "danh_tieng": 5}, "top_2": {"cong_hien": 50}, "top_4": {"cong_hien": 20},
               "top_8": {"cong_hien": 5}},
}
NPC = {"a": {"ma": "a", "ten": "Anh A", "he": "Kim"}, "b": {"ma": "b", "ten": "Bình B", "he": "Mộc"}}


def bang(ta=("Ngươi", "Thủy"), level=5):
    return dbi.sinh_bang(CFG, {}, 1, 0, level, 100, NPC, ta)


def manh():
    b = bang()
    b[-1]["level"] = 99
    return b


def test_cau_hinh_hop_le_va_bat_loi():
    assert cau_hinh._loi_dai_bi(CFG) == []
    xau = copy.deepcopy(CFG)
    xau["so_nguoi"] = 6
    del xau["thuong"]["top_4"]
    xau["npc"]["a"]["tu_chat"] = "la"
    loi = cau_hinh._loi_dai_bi(xau)
    assert any("lũy thừa của 2" in x for x in loi) and any("tu_chat" in x for x in loi)
    xau["so_nguoi"] = 8
    assert any("top_4" in x for x in cau_hinh._loi_dai_bi(xau))


def test_level_npc_tang_theo_thang_va_co_dinh_theo_ky():
    assert dbi.level_npc(CFG, "a", 0, 1, 100) == 5
    assert dbi.level_npc(CFG, "a", 35, 1, 100) == 8
    assert dbi.level_npc(CFG, "a", 35, 1, 6) == 6  # không quá tầng tối đa
    cfg = copy.deepcopy(CFG)
    cfg["tu_chat"]["tot"]["dao_dong"] = 3
    assert dbi.level_npc(cfg, "a", 5, 2, 100) == dbi.level_npc(cfg, "a", 5, 2, 100)


def test_sinh_bang_du_nguoi_va_mot_nguoi_choi():
    b = bang()
    assert len(b) == 8 and sum(x["la_ta"] for x in b) == 1
    assert {"Anh A", "Bình B"} <= {x["ten"] for x in b}
    assert len(bang(None)) == 8 and not any(x["la_ta"] for x in bang(None))


def test_sinh_bang_chi_lay_npc_manh_nhat_khi_thieu_cho():
    cfg = copy.deepcopy(CFG)
    cfg["so_nguoi"] = 4
    cfg["npc"].update(c={"level": 9, "tu_chat": "tot"}, d={"level": 1, "tu_chat": "tot"})
    ten = {x["ma"] for x in dbi.sinh_bang(cfg, {}, 1, 0, 5, 100, NPC, ("T", "Kim")) if x["ma"]}
    assert ten == {"c", "b", "a"}


def test_chay_het_ra_du_hang_va_mot_vo_dich():
    st = dbi.bat_dau(bang(None))
    dbi.chay_het(CFG, st, random.Random(3))
    xh = dbi.xep_hang(st)
    assert len(xh) == 8 and xh[0]["hang"] == "Vô địch"
    assert [x["hang"] for x in xh].count("Top 2") == 1 and [x["hang"] for x in xh].count("Top 4") == 2
    assert [x["hang"] for x in xh].count("Top 8") == 4


def test_nguoi_choi_thang_het_thi_vo_dich():
    st = dbi.bat_dau(manh())
    r = [dbi.tien_vong(CFG, st, random.Random(1), lambda d: True) for _ in range(3)]  # bia 8→4, bán kết 4→2, chung kết 2→1
    assert [x["xong"] for x in r] == [False, False, True]
    assert dbi.nhan_cua(st, st["ta"]) == "vo_dich"


def test_nguoi_choi_thua_tran_dau_roi_dai():
    st = dbi.bat_dau(manh())  # tầng cao nhất, chắc chắn qua vòng bia
    assert dbi.tien_vong(CFG, st, random.Random(1), lambda d: False)["thang"] is True
    r = dbi.tien_vong(CFG, st, random.Random(1), lambda d: False)
    assert r["xong"] and r["thang"] is False and dbi.nhan_cua(st, st["ta"]) == "top_4"


def test_nguoi_choi_yeu_rot_vong_bia():
    st = dbi.bat_dau(bang(level=1))
    r = dbi.tien_vong(CFG, st, random.Random(1), lambda d: True)
    assert r["xong"] and r["thang"] is False and dbi.nhan_cua(st, st["ta"]) == "top_8"


def test_chi_ngoai_mon_tro_len_duoc_du():
    assert not dbi.duoc_du("tap_dich") and dbi.duoc_du("ngoai_mon") and dbi.duoc_du("thanh_tu")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG_TM))
    monkeypatch.setattr(dbi, "load", lambda: copy.deepcopy(CFG))
    monkeypatch.setattr(tm, "load_npc", lambda thu_muc=None: list(NPC.values()))
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                     thu_muc_tong_mon=tmp_path, rng=random.Random(1))
    with app.test_client() as c:
        c.app = app
        yield c


def hap_thu(client, *do_kho):
    with client.app.app_context():
        db.session.add_all([Task(title="Học", difficulty=d, done=True) for d in do_kho])
        db.session.commit()
    return client.post("/tu-tien/hap-thu").get_data(as_text=True)


def dat_bac(client, chuc_vi, level=5):
    with client.app.app_context():
        db.session.get(TongMon, 1).chuc_vi = chuc_vi
        db.session.get(Character, 1).level = level
        db.session.commit()


def test_dai_bi_chua_mo_thi_khong_co_gi(client, monkeypatch):
    monkeypatch.setattr(dbi, "load", lambda: None)
    dat_bac(client, "ngoai_mon")
    hap_thu(client, 10)
    with client.app.app_context():
        assert KichBanDangChay.query.count() == 0 and DaiBiKy.query.count() == 0


def test_tap_dich_chi_xem_bang_xep_hang(client):
    hap_thu(client, 10)
    with client.app.app_context():
        assert KichBanDangChay.query.filter_by(ma="dai_bi").count() == 0
        ky = DaiBiKy.query.one()
        assert not ky.tham_gia and len(ky.xep_hang) == 8 and not any(x["la_ta"] for x in ky.xep_hang)
    html = client.get("/ban-do/khao-hach-dai").get_data(as_text=True)
    assert "Tông Môn Đại Bỉ" in html and "Vô địch" in html and "chỉ xem" in html


def test_chua_toi_ky_thi_khong_mo(client):
    dat_bac(client, "ngoai_mon")
    hap_thu(client, 9)
    with client.app.app_context():
        assert KichBanDangChay.query.count() == 0 and DaiBiKy.query.count() == 0


def test_ngoai_mon_choi_het_giai_va_nhan_thuong(client):
    dat_bac(client, "ngoai_mon", level=40)
    assert 'data-id="1"' in hap_thu(client, 10)
    d = client.get("/kich-ban/1").get_json()
    assert d["ten"] == "Tông Môn Đại Bỉ" and d["lua_chon"][0]["ma"] == "tiep" and len(d["loi_ke"]) == 2
    for _ in range(4):
        d = client.post("/kich-ban/1/chon", data={"chon": "tiep"}).get_json()
        if d["xong"]:
            break
    assert d["xong"] and d["lua_chon"] == [] and any(x.startswith("Hạng: ") for x in d["thay_doi"])
    assert client.post("/kich-ban/1/chon", data={"chon": "tiep"}).status_code == 400
    with client.app.app_context():
        ky = DaiBiKy.query.one()
        assert ky.tham_gia and sum(x["la_ta"] for x in ky.xep_hang) == 1
        row = db.session.get(KichBanDangChay, 1)
        nhan = row.ket_qua
        assert row.xong and nhan in CFG["thuong"]
        assert db.session.get(TongMon, 1).cong_hien_tich_luy >= CFG["thuong"][nhan].get("cong_hien", 0)
        if nhan == "vo_dich":
            assert db.session.get(TienTrinhTheGioi, 1).danh_tieng == 5


def test_dang_do_vao_lai_van_dung_vong(client):
    dat_bac(client, "ngoai_mon", level=40)
    hap_thu(client, 10)
    d1 = client.post("/kich-ban/1/chon", data={"chon": "tiep"}).get_json()
    assert client.get("/kich-ban/1").get_json()["loi_ke"] == d1["loi_ke"]
    assert client.post("/kich-ban/1/chon", data={"chon": "sai"}).status_code == 400


LOI_A = {"dai_bi_truoc": "A nói trước.", "dai_bi_ta_thang": "A thua rồi.", "dai_bi_ta_thua": "A thắng rồi."}


def vao_tran_npc(client, monkeypatch, loi=LOI_A):
    """Người chơi tầng 40 chắc chắn gặp NPC `a` (tầng 50) ở vòng đấu đầu."""
    cfg = copy.deepcopy(CFG)
    cfg["npc"] = {"a": {"level": 50, "tu_chat": "tot"}, "b": {"level": 51, "tu_chat": "tot"}}
    cfg["vo_danh"]["lech"] = [-5, -5]
    monkeypatch.setattr(dbi, "load", lambda: copy.deepcopy(cfg))
    monkeypatch.setattr(tm, "load_npc", lambda thu_muc=None: [{**NPC["a"], "loi": loi}, NPC["b"]])
    dat_bac(client, "ngoai_mon", level=40)
    hap_thu(client, 10)
    client.post("/kich-ban/1/chon", data={"chon": "tiep"})  # vòng đo bia
    return client.post("/kich-ban/1/chon", data={"chon": "tiep"}).get_json()


def test_npc_loi_noi_truoc_va_sau_tran_bang_loi_viet_san(client, monkeypatch):
    d = vao_tran_npc(client, monkeypatch)
    assert d["loi_ke"][0] == "A nói trước."
    assert d["loi_ke"][2] in ("A thua rồi.", "A thắng rồi.")


def test_npc_khong_co_loi_thi_chi_con_loi_ke_chung(client, monkeypatch):
    d = vao_tran_npc(client, monkeypatch, loi={})
    assert "A nói trước." not in d["loi_ke"] and len(d["loi_ke"]) >= 2


def test_npc_loi_do_api_viet_mot_lan_moi_ky_va_luu(client, monkeypatch):
    from game import loi_ke_api
    import config
    goi = []
    monkeypatch.setattr(config, "gemini_api_key", lambda: "k")
    monkeypatch.setattr(loi_ke_api, "dung_loi_thoai", lambda: True)
    monkeypatch.setattr(loi_ke_api, "viet_npc", lambda khoa, **kw: goi.append(kw["moc"]) or f"API {kw['moc']}")
    d = vao_tran_npc(client, monkeypatch)
    assert d["loi_ke"][0] == "API dai_bi_truoc" and d["loi_ke"][2].startswith("API dai_bi_ta_")
    assert goi[0] == "dai_bi_truoc" and len(goi) == 2
    from models import LoiThoaiNpc
    with client.app.app_context():
        hang = {(x.ma_npc, x.moc, x.khoa) for x in LoiThoaiNpc.query.all()}
        assert ("a", "dai_bi_truoc", 1) in hang
