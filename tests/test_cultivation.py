import pytest

from game import cultivation as cv

REALMS = cv.load_realms()
TOI_DA = cv.max_level(REALMS)


def tong_canh_gioi(i):
    dau = sum(r["tang"] for r in REALMS[:i])
    return sum(cv.tu_vi_can(dau + t, REALMS) for t in range(1, REALMS[i]["tang"] + 1))


def test_9_canh_gioi_81_tang():
    assert TOI_DA == 81
    assert REALMS[-1]["name"] == "Độ Kiếp"
    assert cv.ten_canh_gioi(81, REALMS) == ("Độ Kiếp", 9)


def test_tong_tu_vi_moi_canh_gioi_dung_so_diem():
    for i, r in enumerate(REALMS):
        assert abs(tong_canh_gioi(i) - r["diem"] * 10 * r["he_so_chuan"]) <= 9


def test_tang_sau_can_nhieu_hon_tang_truoc():
    assert cv.tu_vi_can(1, REALMS) < cv.tu_vi_can(2, REALMS) < cv.tu_vi_can(9, REALMS)


def test_linh_luc_theo_do_kho_va_he_so():
    assert cv.linh_luc_viec(3) == 30
    assert cv.linh_luc_nhan(30, 1.2, 5) == 180


def test_ten_canh_gioi_qua_ranh_gioi():
    assert cv.ten_canh_gioi(9, REALMS) == ("Luyện Khí", 9)
    assert cv.ten_canh_gioi(10, REALMS) == ("Trúc Cơ", 1)


def test_ten_canh_gioi_vuot_qua_toi_da():
    with pytest.raises(ValueError):
        cv.ten_canh_gioi(TOI_DA + 1, REALMS)


def test_len_tang_trong_canh_gioi():
    can = cv.tu_vi_can(1, REALMS)
    assert cv.cong_tu_vi(1, 0, can - 1, REALMS) == (1, can - 1, 0)
    assert cv.cong_tu_vi(1, 0, can + 5, REALMS) == (2, 5, 1)


def test_khong_tu_qua_canh_gioi_va_giu_phan_du():
    level, tu_vi, len_tang = cv.cong_tu_vi(1, 0, tong_canh_gioi(0) + 50, REALMS)
    assert (level, len_tang) == (9, 8)
    assert tu_vi == cv.tu_vi_can(9, REALMS) + 50
    assert cv.cho_dot_pha(level, tu_vi, REALMS)
    assert cv.dot_pha(level, tu_vi, REALMS) == (10, 50)


def test_chua_du_thi_khong_dot_pha():
    with pytest.raises(ValueError):
        cv.dot_pha(9, 0, REALMS)


def test_o_tang_cao_nhat_tu_vi_khong_vuot_moc():
    level, tu_vi, len_tang = cv.cong_tu_vi(TOI_DA, 0, 10**9, REALMS)
    assert (level, len_tang) == (TOI_DA, 0)
    assert tu_vi == cv.tu_vi_can(TOI_DA, REALMS)
    assert not cv.cho_dot_pha(level, tu_vi, REALMS)
