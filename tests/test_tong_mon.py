import copy
import random

import pytest

from app import create_app
from game import cau_hinh, combat, khao_hach as kh, tong_mon as tm
from models import HoSo, Character, Task, TongMon, VatPhamSoHuu, db

CFG = {
    "thang_moi_luot": 5, "luot_toi_da": 6, "viec_vat": {"cong_hien": [10, 10]}, "thu_mua_phan_tram": 50,
    "bac": {
        "tap_dich": {"linh_khi": 1.0, "luong": 1, "dan": None, "pham_ban": "Phàm"},
        "ngoai_mon": {"linh_khi": 1.15, "luong": 4, "dan": {"ma": "dan_kim_sang_pham", "moi_thang": 12},
                      "pham_ban": "Hoàng"},
    },
    "khao_hach": {"ngoai_mon": {"chu_ky": 12, "level": 4, "cong_hien": 100, "buoc": [
        {"ma": "bia_da", "loai": "do_bia", "level": 4},
        {"ma": "quan_su", "loai": "bien_co", "lua_chon": {
            "nhan_nhin": {"mat_cong_hien": 30}, "hoi_lo": {"mat_linh_thach": 40},
            "doi_chat": {"tran_chenh_tang": 1}}},
        {"ma": "loi_dai", "loai": "loi_dai", "chenh_tang": [-1, 0]},
    ]}},
}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(tm, "load", lambda: copy.deepcopy(CFG))
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path,
                     thu_muc_tong_mon=tmp_path, rng=random.Random(1))
    with app.test_client() as c:
        c.app = app
        yield c


def dat(client, model, **gia_tri):
    with client.app.app_context():
        for k, v in gia_tri.items():
            setattr(db.session.get(model, 1), k, v)
        db.session.commit()


def lay(client, model, ten):
    with client.app.app_context():
        return getattr(db.session.get(model, 1), ten)


def hap_thu(client, *do_kho):
    with client.app.app_context():
        db.session.add_all([Task(title="Học", difficulty=d, done=True) for d in do_kho])
        db.session.commit()
    return client.post("/tu-tien/hap-thu").get_data(as_text=True)


def thi(client, chon=""):
    buoc = lay(client, TongMon, "khao_hach")["buoc"]
    return client.post("/ban-do/khao-hach", data={"buoc": str(buoc), "chon": chon}).get_data(as_text=True)


def test_so_lieu_mau_hop_le_va_file_trong_thi_chua_mo(tmp_path):
    assert cau_hinh.KIEM["tong_mon"](CFG) == []
    (tmp_path / "tong_mon.json").write_text("", encoding="utf-8")
    assert cau_hinh.doc("tong_mon", tmp_path) is None


def test_so_lieu_sai_thi_bao_loi():
    sai = copy.deepcopy(CFG)
    sai["khao_hach"]["ngoai_mon"]["buoc"][0]["loai"] = "la"
    assert cau_hinh.KIEM["tong_mon"](sai)


def test_mo_ky_dung_luc_du_dieu_kien():
    assert tm.mo_ky(CFG, "tap_dich", 4, 100, 11, 12) == "ngoai_mon"
    assert tm.mo_ky(CFG, "tap_dich", 4, 100, 12, 23) is None   # chưa qua kỳ mới
    assert tm.mo_ky(CFG, "tap_dich", 3, 100, 11, 12) is None   # thiếu tu vi
    assert tm.mo_ky(CFG, "tap_dich", 4, 99, 11, 40) is None    # thiếu cống hiến
    assert tm.mo_ky(CFG, "ngoai_mon", 9, 999, 11, 12) is None  # chưa có kỳ Nội môn
    assert tm.ky_sau(12, 12) == 24


def test_bien_co_khong_du_linh_thach():
    buoc = CFG["khao_hach"]["ngoai_mon"]["buoc"][1]
    assert kh.giai(buoc, "hoi_lo", 4, 39, None) is None
    assert kh.giai(buoc, "doi_chat", 4, 0, lambda c: False)["qua"] is False


def test_hap_thu_phat_luong_va_luot(client):
    html = hap_thu(client, 5, 5)
    assert "Lương tạp dịch: +10" in html
    assert lay(client, HoSo, "linh_thach") == 20 and lay(client, TongMon, "luot") == 2


def test_viec_vat_ton_luot(client):
    assert "Chưa có lượt" in client.post("/ban-do/viec-vat").get_data(as_text=True)
    dat(client, TongMon, luot=1)
    client.post("/ban-do/viec-vat")
    assert (lay(client, TongMon, "cong_hien_tich_luy"), lay(client, TongMon, "luot")) == (10, 0)


def test_thi_dau_thi_thang_chuc_va_huong_dai_ngo(client, monkeypatch):
    monkeypatch.setattr(combat, "danh", lambda *a: True)
    dat(client, Character, level=4)
    dat(client, TongMon, cong_hien_tich_luy=100, cong_hien_kha_dung=100)
    assert "Kỳ khảo hạch Ngoại môn đã mở" in hap_thu(client, 5, 5, 2)
    thi(client)
    thi(client, "nhan_nhin")
    assert "Thăng chức Ngoại môn" in thi(client)
    assert lay(client, TongMon, "chuc_vi") == "ngoai_mon" and lay(client, TongMon, "khao_hach") is None
    assert (lay(client, TongMon, "cong_hien_tich_luy"), lay(client, TongMon, "cong_hien_kha_dung")) == (100, 70)
    truoc = lay(client, HoSo, "linh_thach")
    html = hap_thu(client, 4, 4, 4)
    assert "Lương ngoại môn: +48" in html and "Tông môn phát 1" in html
    assert lay(client, HoSo, "linh_thach") == truoc + 12 + 48
    with client.app.app_context():
        assert db.session.get(VatPhamSoHuu, "dan_kim_sang_pham").so_luong == 1


def test_truot_thi_cho_ky_sau(client, monkeypatch):
    monkeypatch.setattr(combat, "danh", lambda *a: False)
    dat(client, TongMon, khao_hach={"ma": "ngoai_mon", "buoc": 2})
    dat(client, Character, level=4)
    assert "Trượt khảo hạch" in thi(client)
    assert lay(client, TongMon, "khao_hach") is None and lay(client, TongMon, "chuc_vi") == "tap_dich"


def test_bam_lai_buoc_cu_khong_tru_hai_lan(client):
    dat(client, TongMon, khao_hach={"ma": "ngoai_mon", "buoc": 2}, cong_hien_kha_dung=50)
    html = client.post("/ban-do/khao-hach", data={"buoc": "1", "chon": "nhan_nhin"}).get_data(as_text=True)
    assert "Bước này đã qua" in html and lay(client, TongMon, "cong_hien_kha_dung") == 50


def test_ban_do_mo_theo_chuc_vi_va_thu_mua(client):
    html = client.get("/ban-do").get_data(as_text=True)
    assert "Vụ Công Đường" in html and "Ngoại Môn" not in html and "???" in html
    dat(client, TongMon, chuc_vi="ngoai_mon")
    assert "Ngoại Môn" in client.get("/ban-do").get_data(as_text=True)
    with client.app.app_context():
        db.session.add(VatPhamSoHuu(ma="dan_kim_sang_pham", so_luong=1))
        db.session.commit()
    assert "Thu Mua" in client.get("/ban-do/phuong-thi").get_data(as_text=True)
    assert "Đã bán" in client.post("/ban-do/ban/dan_kim_sang_pham?noi=phuong_thi").get_data(as_text=True)
    assert lay(client, HoSo, "linh_thach") == 2
    for noi in ("vu_cong_duong", "khu_tap_dich", "khao_hach_dai", "tien_thanh", "son_mach"):
        assert client.get(f"/ban-do?noi={noi}").status_code == 200


def test_tong_mon_chua_mo_game_van_chay(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'x.db'}", thu_muc_cong_phap=tmp_path, thu_muc_su_kien=tmp_path)
    monkey = pytest.MonkeyPatch()
    monkey.setattr(tm, "load", lambda: None)
    c = app.test_client()
    assert "chưa mở" in c.get("/ban-do").get_data(as_text=True)
    assert "Đi lịch luyện" in c.get("/ban-do?noi=son_mach").get_data(as_text=True)
    assert c.post("/ban-do/viec-vat").status_code == 404
    monkey.undo()


def test_dia_diem_co_duong_dan_rieng_va_an_tab(client):
    ban_do = client.get("/ban-do").get_data(as_text=True)
    assert 'href="/ban-do/vu-cong-duong"' in ban_do and "data-may" in ban_do and 'class="tabs"' in ban_do
    trang = client.get("/ban-do/vu-cong-duong").get_data(as_text=True)
    assert "<html" in trang and "Làm việc vặt" in trang and 'class="tabs"' not in trang and "Về bản đồ" not in trang
    ruot = client.get("/ban-do/khu-tap-dich", headers={"HX-Request": "true"}).get_data(as_text=True)
    assert "<html" not in ruot and "Khu Tạp Dịch" in ruot and "data-may" in ruot
    assert client.get("/ban-do/ngoai-mon").status_code == 200  # chưa mở thì chỉ hiện bản đồ


def test_hai_shop_ban_hang_khac_nhau(client):
    tien_thanh = client.get("/tu-tien/phuong-thi?loai=cong_phap").get_data(as_text=True)
    assert "Tàng Thư Lâu" in tien_thanh and "Trận Pháp Các" in tien_thanh and "Đan Dược" not in tien_thanh and "Phù Lục" not in tien_thanh
    canh = client.get("/ban-do/phuong-thi").get_data(as_text=True)  # cảnh toàn màn hình, bảng hàng chỉ hiện khi bấm một gian
    assert "Vạn Bảo Lâu" in canh and "Bách Thảo Đường" in canh and "Quầy Thu Mua" in canh and 'id="tt-popup"' not in canh
    for loai in ("phu", "dan_duoc", "thu_mua"):
        assert 'id="tt-popup"' in client.get(f"/ban-do/phuong-thi?loai={loai}").get_data(as_text=True)
    phuong_thi = client.get("/ban-do/phuong-thi?loai=dan_duoc").get_data(as_text=True)
    assert "Trận Pháp" not in phuong_thi and "Mục hàng" not in phuong_thi  # popup chỉ có hàng của gian vừa bấm, không có thanh chuyển sang gian khác
    assert "Hồi Xuân Đan" in phuong_thi or "Giảm" in phuong_thi
