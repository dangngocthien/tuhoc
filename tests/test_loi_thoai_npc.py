import copy
import random

import pytest

import config
from app import create_app
from game import cau_hinh, loi_ke_api as lka, tong_mon as tm
from models import Character, LoiThoaiNpc, TienTrinhSuKien, TongMon, db
from tests.test_tong_mon import CFG

THE = {"ten": "Liễu", "chuc_danh": "Chấp sự", "tinh_cach": "Lạnh lùng", "xung_ho": "Ta - ngươi",
       "cau_cua_mieng": "Kẻ thắng nói đạo lý.", "dieu_khong_noi": "Từng thua một chiêu."}
NPC_C = {"ma": "c", "ten": "Liễu", "vai": "phan_dien", "chuong": 2, "chuc_danh": "Chấp sự", "tinh_cach": "Lạnh lùng",
         "xung_ho": "Ta - ngươi", "cau_cua_mieng": "Kẻ thắng nói đạo lý.", "dieu_khong_noi": "Từng thua một chiêu.",
         "he": "Thủy", "loi": {"gap_lan_dau": "z1", "sau_thang_chuc": "z2", "sau_dot_pha": "z3"}}
NOI1 = {}


def phan_hoi(chu):
    return {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": chu}]}}]}


def test_prompt_npc_co_the_moc_va_cau_gan_day():
    he_thong, hoi = lka.dung_prompt_npc(the=THE, moc="sau_dot_pha", mau="MẪU", canh_gioi="Trúc Cơ tầng 1",
                                        chuc_vi="Nội môn", da_noi=("câu một", "câu hai"))
    assert "Liễu" in hoi and "Lạnh lùng" in hoi and "Ta - ngươi" in hoi and "MẪU" in hoi
    assert "Từng thua một chiêu" in hoi and "không được nói ra" in hoi
    assert "đột phá" in hoi and "câu một / câu hai" in hoi
    assert "chữ số" in he_thong
    assert "đã nói gần đây" not in lka.dung_prompt_npc(the=THE, moc="gap_lan_dau", mau="M", canh_gioi="c", chuc_vi="v")[1]


def test_viet_npc_loi_hop_le_va_loi(monkeypatch):
    kw = dict(the=THE, moc="gap_lan_dau", mau="M", canh_gioi="Luyện Khí tầng 1", chuc_vi="Tạp dịch")
    monkeypatch.setattr(lka, "_goi", lambda body, khoa, tg: phan_hoi("Ngươi tới rồi."))
    assert lka.viet_npc("k", **kw) == "Ngươi tới rồi."
    assert lka.viet_npc("", **kw) is None
    monkeypatch.setattr(lka, "_goi", lambda body, khoa, tg: phan_hoi("Ngươi có 3 mạng."))
    assert lka.viet_npc("k", **kw) is None  # có chữ số
    monkeypatch.setattr(lka, "_goi", lambda body, khoa, tg: (_ for _ in ()).throw(OSError("mạng")))
    assert lka.viet_npc("k", **kw) is None


def test_npc_hien_chon_moc_va_tra_the():
    ds = lambda cv_, dp=None, npc=NPC_C: tm.npc_hien("ngoai_mon", cv_, [], NOI1, [npc], dot_pha=dp)
    assert [(x["moc"], x["loi"]) for x in ds("ngoai_mon", set())] == [("gap_lan_dau", "z1")]  # lần đầu gặp thắng
    assert ds("noi_mon")[0]["moc"] == "sau_thang_chuc"
    assert [(x["moc"], x["loi"]) for x in ds("noi_mon", set())] == [("sau_dot_pha", "z3")]
    assert ds("noi_mon", {"c"})[0]["moc"] == "sau_thang_chuc"  # đã nói rồi
    khong_loi = {**NPC_C, "loi": {"gap_lan_dau": "z1", "sau_thang_chuc": "z2"}}
    assert ds("noi_mon", set(), khong_loi)[0]["moc"] == "sau_thang_chuc"  # chưa có lời dự phòng thì bỏ qua mốc
    assert ds("noi_mon")[0]["the"]["tinh_cach"] == "Lạnh lùng"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG))
    monkeypatch.setattr(tm, "load_npc", lambda *a, **k: [NPC_C])
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                     thu_muc_tong_mon=tmp_path, rng=random.Random(1))
    with app.test_client() as c:
        c.app = app
        with app.app_context():
            db.session.get(TongMon, 1).chuc_vi = "noi_mon"
            db.session.commit()
        yield c


@pytest.fixture
def api(monkeypatch):
    """Bật key giả và đếm số lần gọi viet_npc; kết quả đổi được qua api.tra."""
    class Api:
        goi, tra = [], "Lời do API"
    a = Api()
    a.goi = []
    monkeypatch.setattr(config, "gemini_api_key", lambda: "k")
    monkeypatch.setattr(lka, "viet_npc", lambda khoa, **kw: (a.goi.append(kw), a.tra)[1])
    return a


def trang(client):
    return client.get("/ban-do/ngoai-mon").get_data(as_text=True)


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_api_goi_mot_lan_roi_luu(client, api):
    assert "Lời do API" in trang(client) and "Lời do API" in trang(client)
    assert len(api.goi) == 1
    assert api.goi[0]["mau"] == "z2" and api.goi[0]["moc"] == "sau_thang_chuc" and api.goi[0]["the"]["ten"] == "Liễu"


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_api_loi_thi_dung_loi_viet_san_va_khong_thu_lai(client, api):
    api.tra = None
    assert "z2" in trang(client) and "z2" in trang(client)
    assert len(api.goi) == 1


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_het_tran_moi_ngay_thi_dung_loi_viet_san(client, api, monkeypatch):
    monkeypatch.setattr(lka, "TRAN_LOI_THOAI", 0)
    assert "z2" in trang(client) and api.goi == []
    monkeypatch.setattr(lka, "TRAN_LOI_THOAI", 1)
    assert "Lời do API" in trang(client)


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_tran_dem_ca_lan_loi_va_cac_npc_khac(client, api, monkeypatch):
    with client.app.app_context():  # đã có một lần gọi hôm nay (của NPC khác)
        from datetime import date
        db.session.add(LoiThoaiNpc(ma_npc="khac", moc="gap_lan_dau", khoa=0, cau="", ngay=date.today().isoformat()))
        db.session.commit()
    monkeypatch.setattr(lka, "TRAN_LOI_THOAI", 1)
    assert "z2" in trang(client) and api.goi == []


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_tat_api_loi_thoai_thi_khong_goi(client, api, monkeypatch):
    monkeypatch.setattr(lka, "LOI_THOAI", False)
    assert "z2" in trang(client) and api.goi == []


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_cau_gan_day_dua_vao_loi_nhac(client, api, monkeypatch):
    with client.app.app_context():
        db.session.add(LoiThoaiNpc(ma_npc="c", moc="gap_lan_dau", khoa=0, cau="Câu cũ."))
        db.session.commit()
    trang(client)
    assert api.goi[0]["da_noi"] == ["Câu cũ."]


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_sau_dot_pha_noi_mot_lan(client, api):
    api.tra = None  # chỉ xem lời viết sẵn
    with client.app.app_context():
        db.session.add(LoiThoaiNpc(ma_npc="*", moc="dot_pha", khoa=0, da_xem=True))
        db.session.commit()
    assert "z3" in trang(client)
    assert "z3" not in trang(client) and "z2" in trang(client)


@pytest.mark.skip(reason="Lời thoại NPC tạm ẩn khỏi bản đồ (đợi làm lại hội thoại)")
def test_sau_dot_pha_dung_api(client, api):
    with client.app.app_context():
        db.session.add(LoiThoaiNpc(ma_npc="*", moc="dot_pha", khoa=0, da_xem=True))
        db.session.commit()
    assert "Lời do API" in trang(client)
    assert api.goi[0]["moc"] == "sau_dot_pha"
    api.tra = "Câu khác"
    assert "Câu khác" in trang(client)  # đã hết lời đột phá, sang mốc thăng chức, gọi mới
    assert api.goi[1]["moc"] == "sau_thang_chuc"


def test_dot_pha_thanh_cong_danh_dau_de_npc_noi(client, api):
    api.tra = None
    with client.app.app_context():
        realms = cau_hinh.doc("canh_gioi")
        realms = realms["realms"] if isinstance(realms, dict) else realms
        char = db.session.get(Character, 1)
        char.level, char.tu_vi = realms[0]["tang"], 10 ** 9
        db.session.get(TienTrinhSuKien, 1).bao_hiem = 200
        db.session.commit()
    client.post("/tu-tien/dot-pha")
    with client.app.app_context():
        assert db.session.get(Character, 1).level > realms[0]["tang"]
        assert LoiThoaiNpc.query.filter_by(ma_npc="*", moc="dot_pha", khoa=1).count() == 1
