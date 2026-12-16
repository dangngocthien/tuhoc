from game import combat
from tests.test_app import client  # noqa: F401


def cham(client, level=1):  # noqa: F811
    from models import ChamMat, db
    with client.app.app_context():
        db.session.add(ChamMat(id=1, vung="ngoai_vi", hang="yeu", ten="Sói", he="Mộc", level=level, bac=0, seed=1))
        db.session.commit()


def nv(m=1, he="Vô"):
    return dict(khi_huyet=100 * m, cong=10 * m, thu=5 * m, toc_danh=100, ti_le_chi_mang=5,
                st_chi_mang=150, ne=3, he=he)


def test_chenh_lon_chac_chan_chenh_nho_theo_xac_suat():
    assert combat.ti_le_thang(nv(), nv(0.6)) == 100
    assert combat.ti_le_thang(nv(), nv(1.6)) == 0
    assert 40 < combat.ti_le_thang(nv(), nv()) < 60


def test_khac_he():
    assert combat.he_so_he("Kim", "Mộc") == 1.2 and combat.he_so_he("Mộc", "Kim") == 0.8
    assert combat.ti_le_thang(nv(he="Kim"), nv(he="Mộc")) > 75


def test_het_luot_thi_khong_danh_duoc(client):  # noqa: F811
    assert "Chưa có lượt" in client.post("/tu-tien/lich-luyen/xuat-phat/ngoai_vi").get_data(as_text=True)


def test_ke_thu_bi_tran_boi_linh_can():
    assert combat.level_ke_thu(3, 0, 0, 81) == 3
    assert combat.level_ke_thu(3, 0, 10000, 81) == 5
    assert combat.level_ke_thu(3, 3, 10000, 81) == 21


def test_thua_thi_ket_thu_va_hien_hop_ok(client, monkeypatch):  # noqa: F811
    from models import ChienDau, KeThu, db
    monkeypatch.setattr(combat, "danh", lambda *a: False)
    with client.app.app_context():
        db.session.get(ChienDau, 1).luot = 1
        db.session.commit()
    cham(client)
    html = client.post("/tu-tien/lich-luyen/danh").get_data(as_text=True)
    assert 'id="tran-dau"' in html and "nhat_ky" in html  # phát lại trận như diễn võ trường
    with client.app.app_context():
        assert KeThu.query.count() == 1


# ---------- Dưỡng thương theo chênh lệch tầng ----------

def test_thang_duong_thuong_theo_chenh_lech():
    assert combat.thang_duong_thuong(0) == 5
    assert combat.thang_duong_thuong(3) == 8       # mỗi tầng địch hơn: +1 tháng
    assert combat.thang_duong_thuong(-2) == 4      # mỗi tầng địch yếu hơn: -0.5 tháng
    assert combat.thang_duong_thuong(-1) == 5      # 4.5 làm tròn lên
    assert combat.thang_duong_thuong(100) == 24    # trần
    assert combat.thang_duong_thuong(-100) == 1    # sàn


def thua_o_khu(client, monkeypatch, level, level_dich):  # noqa: F811
    from models import Character, ChienDau, db
    monkeypatch.setattr(combat, "danh", lambda *a: False)
    with client.app.app_context():
        db.session.get(Character, 1).level = level
        db.session.get(ChienDau, 1).luot = 1
        db.session.commit()
    cham(client, level_dich)
    client.post("/tu-tien/lich-luyen/danh")
    with client.app.app_context():
        return db.session.get(ChienDau, 1).duong_thuong


def test_thua_dich_manh_hon_nhieu_thi_duong_thuong_lau_hon(client, monkeypatch):  # noqa: F811
    manh = thua_o_khu(client, monkeypatch, 1, 8)  # địch tầng 7-9, ta tầng 1
    assert 11 <= manh <= 13


def test_thua_dich_yeu_hon_thi_duong_thuong_ngan_hon(client, monkeypatch):  # noqa: F811
    yeu = thua_o_khu(client, monkeypatch, 9, 1)  # địch tầng 1-3, ta tầng 9
    assert 1 <= yeu <= 2


def test_xuat_phat_tru_luot_va_giu_doi_thu(client):  # noqa: F811
    from models import ChamMat, ChienDau, db
    with client.app.app_context():
        db.session.get(ChienDau, 1).luot = 3
        db.session.commit()
    html = client.post("/tu-tien/lich-luyen/xuat-phat/tham_son").get_data(as_text=True)
    assert "Rút lui" in html
    client.post("/tu-tien/lich-luyen/xuat-phat/hiem_dia")  # đang chạm mặt thì không bốc lại
    with client.app.app_context():
        assert db.session.get(ChienDau, 1).luot == 2
        assert db.session.get(ChamMat, 1).vung == "tham_son"


def test_boc_va_ti_le_thoat():
    import random

    from game import lich_luyen as ll
    r = random.Random(1)
    for _ in range(500):
        level, hang = ll.boc("hiem_dia", 20, 80, r)
        assert 21 <= level <= 28 and hang in combat.CD["hang"]
    assert ll.ti_le_thoat(-3) == 0.9 and ll.ti_le_thoat(10) == 0.25


def test_dau_tap_khong_dong_toi_database(client):  # noqa: F811
    import random

    from game import chi_so
    from models import ChienDau, KeThu, db
    stats, rng = chi_so.load_stats(), random.Random(3)
    ti = [100] + [0] * (len(combat.CD["linh_can_dich"]) - 1)
    thang, d = combat.dau_tap(nv(5), stats, 1, 0, ti, "Bạn tập", "Kim", rng)
    assert thang is True and d["ten"] == "Bạn tập" and d["he"] == "Kim" and d["level"] == 1
    with client.application.app_context():  # thua hay thắng cũng không có gì để ghi
        assert db.session.get(ChienDau, 1).duong_thuong == 0 and KeThu.query.count() == 0
