import pytest

from game import cultivation as cv

REALMS = cv.load_realms()
TOI_DA = cv.max_level(REALMS)


def test_tu_vi_can_tang_theo_cap_so_nhan():
    assert cv.tu_vi_can(1) == 100
    assert cv.tu_vi_can(2) == 130
    assert cv.tu_vi_can(3) == 169


def test_linh_luc_theo_do_kho():
    assert cv.linh_luc_viec(1) == 10
    assert cv.linh_luc_viec(3) == 30
    assert cv.linh_luc_viec(5) == 50


def test_ten_canh_gioi_qua_ranh_gioi():
    assert cv.ten_canh_gioi(1, REALMS) == ("Luyện Khí", 1)
    assert cv.ten_canh_gioi(9, REALMS) == ("Luyện Khí", 9)
    assert cv.ten_canh_gioi(10, REALMS) == ("Trúc Cơ", 1)


def test_ten_canh_gioi_vuot_qua_toi_da():
    with pytest.raises(ValueError):
        cv.ten_canh_gioi(TOI_DA + 1, REALMS)


def test_cong_tu_vi_chua_du_de_len_tang():
    assert cv.cong_tu_vi(1, 0, 99, REALMS) == (1, 99, 0)


def test_cong_tu_vi_du_de_len_1_tang():
    assert cv.cong_tu_vi(1, 0, 100, REALMS) == (2, 0, 1)


def test_cong_tu_vi_len_nhieu_tang_mot_lan():
    # 100 (tầng 1) + 130 (tầng 2) = 230, dư 5
    assert cv.cong_tu_vi(1, 0, 235, REALMS) == (3, 5, 2)


def test_o_tang_cao_nhat_tu_vi_khong_vuot_moc():
    level, tu_vi, len_tang = cv.cong_tu_vi(TOI_DA, 0, 10**9, REALMS)
    assert (level, len_tang) == (TOI_DA, 0)
    assert tu_vi == cv.tu_vi_can(TOI_DA)
