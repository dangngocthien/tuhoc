import io
import json
import urllib.error

import pytest

import config
from game import loi_ke_api as lka

NGU_CANH = dict(su_kien="S", lua_chon="L", ket_qua="K", mau="M", canh_gioi="Luyện Khí tầng 1",
                linh_can="Hỏa", cong_phap="chưa tu công pháp nào")


def phan_hoi(chu, ket_thuc="STOP"):
    return {"candidates": [{"finishReason": ket_thuc, "content": {"parts": [{"text": chu}]}}]}


def gia_lap(monkeypatch, ket_qua):
    """Thay _goi: ket_qua là phản hồi trả về, hoặc ngoại lệ để ném. Trả về danh sách các lần gọi."""
    goi = []

    def _goi(body, khoa, thoi_gian):
        goi.append((body, khoa, thoi_gian))
        if isinstance(ket_qua, Exception):
            raise ket_qua
        return ket_qua
    monkeypatch.setattr(lka, "_goi", _goi)
    return goi


def test_cau_hinh_that_dung_loai_su_kien():
    assert lka.dung_cho("dot_pha")
    assert lka.dung_cho("co_duyen", "dai") and lka.dung_cho("co_duyen", "thien")
    assert not lka.dung_cho("co_duyen", "tieu") and not lka.dung_cho("co_duyen", "trung")
    assert not lka.dung_cho("thuong")


def test_tat_thi_khong_dung(monkeypatch):
    monkeypatch.setattr(lka, "BAT", False)
    assert not lka.dung_cho("dot_pha") and not lka.dung_cho("co_duyen", "thien")


def test_khong_co_key_thi_khong_goi(monkeypatch):
    goi = gia_lap(monkeypatch, phan_hoi("Lời kể mới"))
    assert lka.viet("", **NGU_CANH) is None
    assert goi == []


def test_thanh_cong_tra_chu_da_cat_khoang_trang(monkeypatch):
    goi = gia_lap(monkeypatch, phan_hoi("  Ngươi bước vào cảnh giới mới.\n"))
    assert lka.viet("khoa", **NGU_CANH) == "Ngươi bước vào cảnh giới mới."
    body, khoa, thoi_gian = goi[0]
    assert khoa == "khoa" and thoi_gian == lka.THOI_GIAN_CHO
    assert body["generationConfig"]["maxOutputTokens"] == lka.TOKEN_TOI_DA
    assert body["generationConfig"]["thinkingConfig"] == {"thinkingLevel": lka.MUC_SUY_NGHI}


def test_prompt_co_ngu_canh_nhung_khong_co_chu_so():
    he_thong, hoi = lka.dung_prompt(**NGU_CANH)
    assert "Luyện Khí tầng 1" in hoi and "Hỏa" in hoi and "K" in hoi and "M" in hoi
    assert "không được đổi" in hoi and "không viết chữ số" in he_thong.lower()


def test_bo_phan_suy_nghi_khi_de_rong(monkeypatch):
    monkeypatch.setattr(lka, "MUC_SUY_NGHI", "")
    goi = gia_lap(monkeypatch, phan_hoi("Xong rồi"))
    lka.viet("khoa", **NGU_CANH)
    assert "thinkingConfig" not in goi[0][0]["generationConfig"]


def test_bo_qua_phan_suy_nghi_cua_model(monkeypatch):
    gia_lap(monkeypatch, {"candidates": [{"finishReason": "STOP", "content": {"parts": [
        {"text": "đang nghĩ", "thought": True}, {"text": "Lời kể thật"}]}}]})
    assert lka.viet("khoa", **NGU_CANH) == "Lời kể thật"


@pytest.mark.parametrize("chu", ["", "   ", "Ngươi nhận được 500 linh thạch", "**Thành công**", "# Tiêu đề", "chữ " * 400])
def test_ket_qua_khong_hop_le_thi_none(monkeypatch, chu):
    gia_lap(monkeypatch, phan_hoi(chu))
    assert lka.viet("khoa", **NGU_CANH) is None


def test_bi_cat_giua_chung_thi_none(monkeypatch):
    gia_lap(monkeypatch, phan_hoi("Ngươi bước vào cảnh", ket_thuc="MAX_TOKENS"))
    assert lka.viet("khoa", **NGU_CANH) is None


@pytest.mark.parametrize("loi", [
    TimeoutError("quá giờ"),
    urllib.error.URLError("mất mạng"),
    urllib.error.HTTPError("u", 429, "hết hạn mức", {}, io.BytesIO(b"quota")),
    ValueError("JSON hỏng"),
])
def test_loi_goi_thi_none(monkeypatch, loi):
    gia_lap(monkeypatch, loi)
    assert lka.viet("khoa", **NGU_CANH) is None


@pytest.mark.parametrize("hong", [{}, {"candidates": []}, {"candidates": [{"finishReason": "STOP"}]}])
def test_phan_hoi_thieu_truong_thi_none(monkeypatch, hong):
    gia_lap(monkeypatch, hong)
    assert lka.viet("khoa", **NGU_CANH) is None


def test_goi_http_that_dat_key_trong_header_khong_trong_url(monkeypatch):
    thu = {}

    class PhanHoi(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

    def urlopen(yeu_cau, timeout):
        thu["url"], thu["header"], thu["timeout"] = yeu_cau.full_url, dict(yeu_cau.header_items()), timeout
        return PhanHoi(json.dumps(phan_hoi("ok")).encode())
    monkeypatch.setattr(lka.urllib.request, "urlopen", urlopen)
    assert lka._lay_chu(lka._goi({}, "BI_MAT", 8)) == "ok"
    assert "BI_MAT" not in thu["url"] and lka.MODEL in thu["url"]
    assert thu["header"]["X-goog-api-key"] == "BI_MAT" and thu["timeout"] == 8
