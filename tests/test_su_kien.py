import json
import random

import pytest

from app import create_app
import config
from game import cultivation as cv, loi_ke_api as lka, su_kien as sk
from models import Character, HoSo, TienTrinhSuKien, TienTrinhTheGioi, db

REALMS = cv.load_realms()


class Rng(random.Random):
    """random() trả giá trị cố định; randint/choice vẫn ngẫu nhiên có hạt giống."""
    def __init__(self, gia_tri):
        super().__init__(1)
        self.gia_tri = gia_tri

    def random(self):
        return self.gia_tri


def thuong(ma="t1", loai="tu_vi"):
    return {"ma": ma, "ten": "T", "noi_dung": "N", "lua_chon": [{"nhan": "A", "ket_qua": "KQ", "loai": loai}]}


def co_duyen(ma, so_bien_the=1):
    return {"ma": ma, "ten": "C", "mo_ta": "M", "bien_the": [
        {"loai": "quai", "chuong_ngai": "CN", "thanh_cong": "OK", "that_bai": "XUI"}] * so_bien_the}


DATA = {"thuong": [thuong()], "tieu": [co_duyen("tieu_a")], "trung": [co_duyen("trung_a")],
        "dai": [co_duyen("dai_a")], "thien": [co_duyen("thien_a")], "dot_pha": []}


# ---------- Đột phá ----------

def test_ti_le_dot_pha_theo_canh_gioi_va_bao_hiem():
    assert sk.ti_le_dot_pha(9, REALMS) == 90           # Luyện Khí tầng 9 -> Trúc Cơ
    assert sk.ti_le_dot_pha(72, REALMS) == 35          # Đại Thừa tầng 9 -> Độ Kiếp
    assert sk.ti_le_dot_pha(9, REALMS, 15) == 100      # không vượt 100
    assert sk.ti_le_dot_pha(72, REALMS, 10) == 45


def test_thu_dot_pha_so_voi_ti_le():
    assert sk.thu_dot_pha(9, REALMS, 0, Rng(0.89))
    assert not sk.thu_dot_pha(9, REALMS, 0, Rng(0.90))


def test_loi_ke_dot_pha_co_mac_dinh():
    assert "Trúc Cơ" in sk.loi_ke_dot_pha({"dot_pha": []}, "Trúc Cơ", True)
    data = {"dot_pha": [{"canh_gioi": "Trúc Cơ", "thanh_cong": "A", "that_bai": "B"}]}
    assert sk.loi_ke_dot_pha(data, "Trúc Cơ", False) == "B"


# ---------- Chọn sự kiện ----------

def test_ti_le_cap_cong_lai_100():
    assert sum(c["trong"] for c in sk.CAP.values()) == 100


def test_chon_thuong_hoac_co_duyen_theo_ti_le():
    assert sk.chon_su_kien(DATA, [], Rng(0.5))["loai"] == "thuong"
    assert sk.chon_su_kien(DATA, [], Rng(0.0))["loai"] == "co_duyen"


def test_su_kien_hang_ngay_moi_5_thang():
    assert sk.THANG_MOI_SU_KIEN == 5


def test_dai_thien_khong_roi_o_su_kien_hang_ngay():
    assert (sk.CAP["dai"]["trong"], sk.CAP["thien"]["trong"]) == (0, 0)
    rng = random.Random(7)
    cap = {sk.chon_su_kien(DATA, [], rng).get("cap") for _ in range(2000)}
    assert cap == {None, "tieu", "trung"}  # None là sự kiện thường


def test_cap_roi_trung_ma_het_noi_dung_thi_thanh_su_kien_thuong():
    data = {**DATA, "tieu": [], "trung": []}
    cho = sk.chon_su_kien(data, [], Rng(0.0))
    assert cho["loai"] == "thuong"


def test_khong_co_noi_dung_thi_khong_co_su_kien():
    assert sk.chon_su_kien({k: [] for k in DATA}, [], Rng(0.0)) is None


# ---------- Kết quả ----------

def giai(cho, chon, rng, tu_vi=100, linh_thach=500, level=1, data=DATA):
    return sk.giai_quyet(data, cho, chon, level, tu_vi, linh_thach, REALMS, rng)


def test_thuong_tu_vi_va_linh_thach():
    cho = {"loai": "thuong", "ma": "t1"}
    assert giai(cho, "0", Rng(0))["d_tu_vi"] == round(sk.THUONG_TU_VI * cv.tu_vi_can(1, REALMS))
    data = {**DATA, "thuong": [thuong(loai="linh_thach")]}
    assert 8 <= giai(cho, "0", Rng(0), data=data)["d_linh_thach"] <= 20


def test_thuong_mat_linh_thach_khong_am():
    cho = {"loai": "thuong", "ma": "t1"}
    data = {**DATA, "thuong": [thuong(loai="mat_linh_thach")]}
    assert giai(cho, "0", Rng(0), linh_thach=2, data=data)["d_linh_thach"] == -2
    assert giai(cho, "0", Rng(0), linh_thach=0, data=data)["d_linh_thach"] == 0


def test_lua_chon_khong_hop_le():
    assert giai({"loai": "thuong", "ma": "t1"}, "9", Rng(0)) is None
    assert giai({"loai": "co_duyen", "cap": "tieu", "ma": "tieu_a", "bv": 0}, "abc", Rng(0)) is None
    assert giai({"loai": "thuong", "ma": "khong_co"}, "0", Rng(0)) is None


def test_co_duyen_thanh_cong_va_can_than_nua_thuong():
    cho = {"loai": "co_duyen", "cap": "tieu", "ma": "tieu_a", "bv": 0}
    xong = giai(cho, "xong", Rng(0.0))
    assert xong["thanh_cong"] and xong["text"] == "OK"
    assert xong["d_tu_vi"] == round(0.10 * cv.tu_vi_can(1, REALMS))
    assert 15 <= xong["d_linh_thach"] <= 25
    ct = giai(cho, "can_than", Rng(0.0))
    assert ct["d_tu_vi"] == round(xong["d_tu_vi"] * 0.5)


def test_co_duyen_ti_le_lay_va_can_than_de_hon():
    assert sk.ti_le_lay("dai") == 0.45
    assert sk.ti_le_lay("dai", "can_than") == pytest.approx(0.60)
    assert sk.ti_le_lay("tieu", "can_than") == 0.95  # trần
    cho = {"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0}
    assert not giai(cho, "xong", Rng(0.5))["thanh_cong"]
    assert giai(cho, "can_than", Rng(0.5))["thanh_cong"]


def test_roi_di_khong_duoc_khong_mat():
    kq = giai({"loai": "co_duyen", "cap": "thien", "ma": "thien_a", "bv": 0}, "roi_di", Rng(0.99))
    assert (kq["d_tu_vi"], kq["d_linh_thach"], kq["bien_mat"]) == (0, 0, False)


def test_truot_phat_theo_cap():
    def truot(cap, ma):
        return giai({"loai": "co_duyen", "cap": cap, "ma": ma, "bv": 0}, "xong", Rng(0.999), tu_vi=200, linh_thach=1000)
    assert (truot("tieu", "tieu_a")["d_tu_vi"], truot("tieu", "tieu_a")["d_linh_thach"]) == (0, 0)
    assert -20 <= truot("trung", "trung_a")["d_linh_thach"] <= -10
    assert truot("dai", "dai_a")["d_tu_vi"] == -20
    assert truot("thien", "thien_a")["d_tu_vi"] == -40
    assert not truot("thien", "thien_a")["bien_mat"]


def test_chi_dai_thien_bien_mat_khi_lay_duoc():
    def lay(cap, ma):
        return giai({"loai": "co_duyen", "cap": cap, "ma": ma, "bv": 0}, "xong", Rng(0.0))["bien_mat"]
    assert [lay("tieu", "tieu_a"), lay("trung", "trung_a"), lay("dai", "dai_a"), lay("thien", "thien_a")] == \
        [False, False, True, True]


def test_phan_thuong_nhan_theo_canh_gioi():
    cho = {"loai": "co_duyen", "cap": "tieu", "ma": "tieu_a", "bv": 0}
    kq = giai(cho, "xong", Rng(0.0), level=10)  # Trúc Cơ: ×2
    assert 30 <= kq["d_linh_thach"] <= 50


# ---------- Kiểm tra nội dung ----------

def test_loi_muc_bat_loi(tmp_path):
    assert sk.loi_muc("thuong", thuong()) == []
    assert sk.loi_muc("thuong", thuong(loai="la")) != []
    assert sk.loi_muc("tieu", {"ma": "x", "ten": "y", "mo_ta": "z", "bien_the": []}) != []
    (tmp_path / "tieu.json").write_text(json.dumps([co_duyen("a"), {"ma": "hong"}]), encoding="utf-8")
    (tmp_path / "dai.json").write_text("{không phải json", encoding="utf-8")
    data, loi = sk.load_su_kien(tmp_path)
    assert [m["ma"] for m in data["tieu"]] == ["a"] and data["dai"] == [] and len(loi) == 2


def test_noi_dung_that_hop_le():
    data, loi = sk.load_su_kien()
    assert loi == []


# ---------- Route ----------

@pytest.fixture
def client(tmp_path):
    thu_muc = tmp_path / "su_kien"
    thu_muc.mkdir()
    for ten in ("thuong", "tieu", "trung", "dai", "thien"):
        (thu_muc / f"{ten}.json").write_text(json.dumps(DATA[ten]), encoding="utf-8")
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", thu_muc_cong_phap=tmp_path,
                     thu_muc_su_kien=thu_muc, rng=Rng(0.5))
    with app.test_client() as c:
        c.app = app
        yield c


def dat(client, **kw):
    with client.app.app_context():
        for model, ten in ((Character, "char"), (HoSo, "ho"), (TienTrinhSuKien, "tien")):
            for k in [k for k in kw if k.startswith(ten + "_")]:
                setattr(db.session.get(model, 1), k[len(ten) + 1:], kw[k])
        db.session.commit()


def lay(client, model, truong):
    with client.app.app_context():
        return getattr(db.session.get(model, 1), truong)


def test_chon_xong_thi_het_va_nhan_thuong(client):
    dat(client, tien_cho={"loai": "thuong", "ma": "t1"})
    html = client.get("/tu-tien").get_data(as_text=True)
    assert "su-kien" in html and "N" in html
    html = client.post("/tu-tien/su-kien/chon", data={"chon": "0"}).get_data(as_text=True)
    assert "KQ" in html and "+" in html
    assert lay(client, TienTrinhSuKien, "cho") is None
    assert lay(client, Character, "tu_vi") > 0


def test_thang_du_con_lai_sinh_su_kien_tiep_sau_khi_chon(client):
    dat(client, tien_thang_du=sk.THANG_MOI_SU_KIEN, tien_cho={"loai": "thuong", "ma": "t1"})
    client.post("/tu-tien/su-kien/chon", data={"chon": "0"})
    assert lay(client, TienTrinhSuKien, "cho") is not None
    assert lay(client, TienTrinhSuKien, "thang_du") == 0


def test_chua_chon_thi_su_kien_van_con_va_khong_sinh_them(client):
    dat(client, tien_thang_du=25, tien_cho={"loai": "thuong", "ma": "t1"})
    client.post("/tu-tien/su-kien/chon", data={"chon": "99"})
    assert lay(client, TienTrinhSuKien, "cho") == {"loai": "thuong", "ma": "t1"}
    assert lay(client, TienTrinhSuKien, "thang_du") == 25


def test_hap_thu_sinh_su_kien_khi_du_thang(client):
    with client.app.app_context():
        from models import Task
        db.session.add(Task(title="x", difficulty=5, done=True))
        db.session.add(Task(title="y", difficulty=5, done=True))  # 10 tháng tu luyện
        db.session.commit()
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert lay(client, TienTrinhSuKien, "cho") is not None
    assert "su-kien" in html and lay(client, TienTrinhSuKien, "thang_du") == 10 - sk.THANG_MOI_SU_KIEN


def test_cung_cap_bien_mat_sau_khi_lay_dai(client):
    dat(client, tien_cho={"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0})
    client.app.rng.random = lambda: 0.0
    client.post("/tu-tien/su-kien/chon", data={"chon": "xong"})
    assert lay(client, TienTrinhTheGioi, "da_lay") == ["dai_a"]


def test_su_kien_bi_xoa_khoi_du_lieu_thi_bo_qua(client):
    dat(client, tien_cho={"loai": "thuong", "ma": "da_xoa"})
    assert "không còn nữa" in client.post("/tu-tien/su-kien/chon", data={"chon": "0"}).get_data(as_text=True)
    assert lay(client, TienTrinhSuKien, "cho") is None


def can_dot_pha(client):
    dat(client, char_level=9, char_tu_vi=cv.tu_vi_can(9, REALMS))


def test_dot_pha_that_bai_mat_tu_vi_va_cong_bao_hiem(client):
    can_dot_pha(client)
    client.app.rng.random = lambda: 0.99
    html = client.post("/tu-tien/dot-pha").get_data(as_text=True)
    can = cv.tu_vi_can(9, REALMS)
    assert "thất bại" in html
    assert lay(client, Character, "level") == 9
    assert lay(client, Character, "tu_vi") == can - round(0.3 * can)
    assert lay(client, TienTrinhSuKien, "bao_hiem") == 5


def test_dot_pha_thanh_cong_xoa_bao_hiem(client):
    can_dot_pha(client)
    dat(client, tien_bao_hiem=10)
    client.app.rng.random = lambda: 0.0
    assert "thành công" in client.post("/tu-tien/dot-pha").get_data(as_text=True)
    assert lay(client, Character, "level") == 10
    assert lay(client, TienTrinhSuKien, "bao_hiem") == 0


def test_dot_pha_that_bai_khi_it_tu_vi_khong_am(client):
    can_dot_pha(client)
    dat(client, char_tu_vi=cv.tu_vi_can(9, REALMS))  # đủ để đột phá nhưng thử trượt
    client.app.rng.random = lambda: 0.99
    client.post("/tu-tien/dot-pha")
    assert lay(client, Character, "tu_vi") >= 0


# ---------- Lời kể do API viết ----------

@pytest.fixture
def api(monkeypatch):
    """Bật key giả; trả về danh sách các lần gọi. Đặt api.chu để đổi lời API trả về, None = lỗi."""
    class Api(list):
        chu = "LỜI KỂ TỪ API"
    ghi = Api()
    monkeypatch.setattr(config, "gemini_api_key", lambda: "khoa")
    monkeypatch.setattr(lka, "viet", lambda khoa, **nc: (ghi.append(nc), ghi.chu)[1])
    return ghi


def test_co_duyen_dai_dung_loi_ke_api_va_giu_nguyen_ket_qua(client, api):
    dat(client, tien_cho={"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0})
    client.app.rng.random = lambda: 0.0  # lấy được
    html = client.post("/tu-tien/su-kien/chon", data={"chon": "xong"}).get_data(as_text=True)
    assert "LỜI KỂ TỪ API" in html and "OK" not in html  # lời viết sẵn bị thay, không hiện song song
    assert len(api) == 1 and "thành công" not in api[0]["ket_qua"] and "lấy được" in api[0]["ket_qua"]
    assert lay(client, Character, "tu_vi") > 0 and lay(client, TienTrinhTheGioi, "da_lay") == ["dai_a"]


def test_co_duyen_that_bai_bao_ket_qua_that_bai_cho_api(client, api):
    dat(client, char_tu_vi=100, tien_cho={"loai": "co_duyen", "cap": "thien", "ma": "thien_a", "bv": 0})
    client.app.rng.random = lambda: 0.99  # trượt
    client.post("/tu-tien/su-kien/chon", data={"chon": "xong"})
    assert "thất bại" in api[0]["ket_qua"] and api[0]["lua_chon"] == "xông thẳng vào"


def test_co_duyen_api_loi_thi_dung_loi_ke_viet_san(client, api):
    api.chu = None
    dat(client, tien_cho={"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0})
    client.app.rng.random = lambda: 0.0
    html = client.post("/tu-tien/su-kien/chon", data={"chon": "xong"}).get_data(as_text=True)
    assert "OK" in html and lay(client, Character, "tu_vi") > 0


@pytest.mark.parametrize("cap, ma", [("tieu", "tieu_a"), ("trung", "trung_a")])
def test_co_duyen_nho_khong_goi_api(client, api, cap, ma):
    dat(client, tien_cho={"loai": "co_duyen", "cap": cap, "ma": ma, "bv": 0})
    client.post("/tu-tien/su-kien/chon", data={"chon": "xong"})
    assert api == []


def test_su_kien_thuong_va_roi_di_khong_goi_api(client, api):
    dat(client, tien_cho={"loai": "thuong", "ma": "t1"})
    client.post("/tu-tien/su-kien/chon", data={"chon": "0"})
    dat(client, tien_cho={"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0})
    client.post("/tu-tien/su-kien/chon", data={"chon": "roi_di"})
    assert api == []


def test_khong_co_key_thi_khong_goi_api(client, monkeypatch):
    goi = []
    monkeypatch.setattr(lka, "viet", lambda khoa, **nc: goi.append(nc))
    dat(client, tien_cho={"loai": "co_duyen", "cap": "dai", "ma": "dai_a", "bv": 0})
    client.app.rng.random = lambda: 0.0
    assert "OK" in client.post("/tu-tien/su-kien/chon", data={"chon": "xong"}).get_data(as_text=True)
    assert goi == []


def test_dot_pha_thanh_cong_dung_loi_ke_api(client, api):
    can_dot_pha(client)
    client.app.rng.random = lambda: 0.0
    html = client.post("/tu-tien/dot-pha").get_data(as_text=True)
    assert "LỜI KỂ TỪ API" in html and "Trúc Cơ" in api[0]["su_kien"] and "thành công" in api[0]["ket_qua"]
    assert lay(client, Character, "level") == 10


def test_dot_pha_that_bai_van_tru_tu_vi_va_cong_bao_hiem_khi_dung_api(client, api):
    can_dot_pha(client)
    client.app.rng.random = lambda: 0.99
    html = client.post("/tu-tien/dot-pha").get_data(as_text=True)
    can = cv.tu_vi_can(9, REALMS)
    assert "LỜI KỂ TỪ API" in html and "thất bại" in api[0]["ket_qua"]
    assert lay(client, Character, "tu_vi") == can - round(0.3 * can)
    assert lay(client, TienTrinhSuKien, "bao_hiem") == 5


def test_dot_pha_api_loi_thi_van_ke_bang_cau_mac_dinh(client, api):
    api.chu = None
    can_dot_pha(client)
    client.app.rng.random = lambda: 0.0
    assert "Trúc Cơ" in client.post("/tu-tien/dot-pha").get_data(as_text=True)
    assert lay(client, Character, "level") == 10
