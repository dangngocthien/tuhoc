import pytest

from game import chan_truyen as ct, combat, cau_hinh, tong_mon as tm, the_gioi as tg, vat_pham as vp
from models import ChienDau, HoSo, KeThu, TienTrinhChanTruyen, TongMon, VatPhamSoHuu, db
from tests.test_the_gioi import BAC, TG, TM, app, dat, lay, post  # noqa: F401

CTC = {"bao_kho_pham": ["Hoàng", "Địa"], "tang_kinh_pham": ["Phàm", "Địa"],
       "ban_menh": {"he_so_moi_canh_gioi": 0.5, "cong_hien": 40},
       "tran_tong": {"ma": ["pb_kim_dia"], "han_thang": 10, "cong_hien": 60}}


@pytest.fixture
def app_ct(app, monkeypatch):
    monkeypatch.setattr(tm, "load", lambda: {**TM, "bac": {**TM["bac"], "chan_truyen": BAC}})
    monkeypatch.setattr(tg, "load", lambda: {**TG, "chan_truyen": CTC})
    dat(app, TongMon, chuc_vi="chan_truyen", cong_hien_kha_dung=100)
    return app


def so_huu(app, ma, deo=False):
    with app.app_context():
        db.session.add(VatPhamSoHuu(ma=ma, so_luong=1, deo=deo))
        db.session.commit()


def cham(app):
    from models import ChamMat
    with app.app_context():
        db.session.add(ChamMat(id=1, vung="ngoai_vi", hang="yeu", ten="Sói", he="Mộc", level=1, bac=0, seed=1))
        db.session.commit()


def cong_khi_danh(app, monkeypatch):
    """Chỉ số công của ta lúc vào một trận Lịch Luyện."""
    thay = []
    monkeypatch.setattr(combat, "danh", lambda ta, *a: thay.append(ta["cong"]) or True)
    dat(app, ChienDau, luot=1, duong_thuong=0)
    cham(app)
    app.test_client().post("/tu-tien/lich-luyen/danh")
    return thay[-1]


# ---------- Công thức ----------

def test_he_so_va_buff_ban_menh():
    assert ct.he_so_ban_menh(CTC, 0) == 1 and ct.he_so_ban_menh(CTC, 4) == 3
    assert ct.buff_ban_menh({"buff": {"cong": 10}}, CTC, 2) == {"cong": 20}


def test_thang_con_va_gop():
    assert ct.thang_con(30, 25) == 5 and ct.thang_con(30, 30) == 0 and ct.thang_con(30, 99) == 0
    assert ct.gop({"cong": 1, "thu": 2}, {"cong": 3}) == {"cong": 4, "thu": 2}


# ---------- Kiểm tra cấu hình ----------

def test_cau_hinh_chan_truyen():
    assert cau_hinh._loi_the_gioi({**TG, "chan_truyen": CTC}) == []
    assert cau_hinh._loi_the_gioi(TG) == []  # không có khóa = chưa mở, không lỗi
    xau = {**CTC, "bao_kho_pham": ["Thiên"], "tran_tong": {"ma": [], "han_thang": 0, "cong_hien": 1}}
    loi = "\n".join(cau_hinh._loi_the_gioi({**TG, "chan_truyen": xau}))
    assert "bao_kho_pham" in loi and "tran_tong.ma" in loi and "han_thang" in loi
    assert "thiếu" in "\n".join(cau_hinh._loi_the_gioi({**TG, "chan_truyen": {}}))


# ---------- Bản mệnh ----------

def test_ban_menh_chon_mot_lan_khong_deo_khong_ban(app_ct):
    so_huu(app_ct, "pb_kim_hoang", deo=True)
    post(app_ct, "/ban-do/ban-menh/pb_kim_dia")  # chưa có thì không chọn được
    assert lay(app_ct, TienTrinhChanTruyen, "ban_menh") is None
    post(app_ct, "/ban-do/ban-menh/pb_kim_hoang")
    assert lay(app_ct, TienTrinhChanTruyen, "ban_menh") == "pb_kim_hoang"
    assert lay(app_ct, TongMon, "cong_hien_kha_dung") == 60
    with app_ct.app_context():
        assert db.session.get(VatPhamSoHuu, "pb_kim_hoang").deo is False
    so_huu(app_ct, "pb_moc_hoang")
    post(app_ct, "/ban-do/ban-menh/pb_moc_hoang")  # chọn lần hai: không đổi, không trừ
    assert lay(app_ct, TienTrinhChanTruyen, "ban_menh") == "pb_kim_hoang"
    assert lay(app_ct, TongMon, "cong_hien_kha_dung") == 60
    post(app_ct, "/tu-tien/vat-pham/pb_kim_hoang/deo")
    post(app_ct, "/ban-do/ban/pb_kim_hoang")
    with app_ct.app_context():
        x = db.session.get(VatPhamSoHuu, "pb_kim_hoang")
        assert x is not None and x.deo is False


def test_ban_menh_khong_du_cong_hien_hoac_chua_la_chan_truyen(app_ct):
    so_huu(app_ct, "pb_kim_hoang")
    dat(app_ct, TongMon, cong_hien_kha_dung=39)
    post(app_ct, "/ban-do/ban-menh/pb_kim_hoang")
    assert lay(app_ct, TienTrinhChanTruyen, "ban_menh") is None
    dat(app_ct, TongMon, chuc_vi="noi_mon", cong_hien_kha_dung=100)
    assert post(app_ct, "/ban-do/ban-menh/pb_kim_hoang").status_code == 404


def test_ban_menh_tang_chi_so_khi_danh(app_ct, monkeypatch):
    truoc = cong_khi_danh(app_ct, monkeypatch)
    so_huu(app_ct, "pb_kim_hoang")
    post(app_ct, "/ban-do/ban-menh/pb_kim_hoang")
    assert cong_khi_danh(app_ct, monkeypatch) > truoc


# ---------- Trấn Tông Chi Bảo ----------

def test_muon_tran_tong_co_han(app_ct, monkeypatch):
    truoc = cong_khi_danh(app_ct, monkeypatch)
    post(app_ct, "/ban-do/tran-tong/pb_kim_hoang")  # không nằm trong danh sách mượn
    assert lay(app_ct, TienTrinhChanTruyen, "muon") is None
    post(app_ct, "/ban-do/tran-tong/pb_kim_dia")
    assert lay(app_ct, TienTrinhChanTruyen, "muon") == "pb_kim_dia"
    assert lay(app_ct, TienTrinhChanTruyen, "thang_het_muon") == 10
    assert lay(app_ct, TongMon, "cong_hien_kha_dung") == 40
    assert cong_khi_danh(app_ct, monkeypatch) > truoc
    dat(app_ct, TongMon, cong_hien_kha_dung=100)
    post(app_ct, "/ban-do/tran-tong/pb_kim_dia")  # đang mượn thì không mượn thêm, không trừ
    assert lay(app_ct, TongMon, "cong_hien_kha_dung") == 100
    dat(app_ct, HoSo, thang_tu_luyen=10)  # hết hạn
    assert cong_khi_danh(app_ct, monkeypatch) == truoc
    post(app_ct, "/ban-do/tran-tong/pb_kim_dia")  # hết hạn thì mượn lại được
    assert lay(app_ct, TienTrinhChanTruyen, "thang_het_muon") == 20


def test_khong_muon_mon_da_co(app_ct):
    so_huu(app_ct, "pb_kim_dia")
    post(app_ct, "/ban-do/tran-tong/pb_kim_dia")
    assert lay(app_ct, TienTrinhChanTruyen, "muon") is None and lay(app_ct, TongMon, "cong_hien_kha_dung") == 100


def test_bao_kho_chan_truyen_co_dia_pham_tru_tran_tong(app_ct):
    html = app_ct.test_client().get("/ban-do/chan-truyen?muc=bao_kho").get_data(as_text=True)
    ds = vp.load()[0]
    dia = next(m for m, x in ds.items() if x["kieu"] == "phap_bao" and x["pham"] == "Địa" and m != "pb_kim_dia")
    assert ds[dia]["ten"] in html and ds["pb_kim_dia"]["ten"] not in html
    dat(app_ct, TongMon, cong_hien_kha_dung=10 ** 6)
    post(app_ct, f"/ban-do/bao-kho/{dia}")
    with app_ct.app_context():
        assert db.session.get(VatPhamSoHuu, dia) is not None


# ---------- Phù hộ mệnh ----------

PHU = {"ma": "phu_ho_menh", "ten": "Hộ Mệnh Phù", "pham": "Địa", "loai": "ho_menh", "mo_ta": "Cứu mạng.", "kieu": "phu", "gia": 1}


def test_phu_ho_menh_hop_le_va_hieu_ung():
    assert vp._hop_le({k: PHU[k] for k in ("ma", "ten", "pham", "loai", "mo_ta")}, "phu")
    assert vp.ap_phu({"cong": 5}, PHU)["ho_menh"] == 100
    assert "không bị thương" in vp.hieu_ung(PHU)


@pytest.mark.parametrize("deo", [True, False])
def test_thua_co_phu_ho_menh_khong_thuong_khong_ket_thu(app_ct, monkeypatch, deo):
    ds, loi = vp.load()
    monkeypatch.setattr(vp, "load", lambda *a: ({**ds, "phu_ho_menh": PHU}, loi))
    monkeypatch.setattr(combat, "danh", lambda *a: False)
    so_huu(app_ct, "phu_ho_menh", deo=deo)
    cham(app_ct)
    app_ct.test_client().post("/tu-tien/lich-luyen/danh")
    with app_ct.app_context():
        assert (db.session.get(ChienDau, 1).duong_thuong == 0) is deo
        assert (KeThu.query.count() == 0) is deo
        assert (db.session.get(VatPhamSoHuu, "phu_ho_menh") is None) is deo  # đeo thì dùng xong mất
