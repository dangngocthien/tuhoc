from game import combat
from tests.test_app import client  # noqa: F401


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
    assert "Chưa có lượt" in client.post("/tu-tien/lich-luyen/danh/0/0/yeu").get_data(as_text=True)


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
    html = client.post("/tu-tien/lich-luyen/danh/0/0/yeu").get_data(as_text=True)
    assert "hop-nen" in html and "Kẻ thù cũ" in html
    assert "chien-truong" in html  # hoạt ảnh chém có mặt trong hộp kết quả
    with client.app.app_context():
        assert KeThu.query.count() == 1
