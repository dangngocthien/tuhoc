import pytest

import config
from game import bi_canh, dai_bi, the_gioi, tong_mon


@pytest.fixture(autouse=True)
def khong_goi_api_that(monkeypatch):
    """Test không bao giờ gọi Gemini thật, kể cả khi .env có key."""
    monkeypatch.setattr(config, "gemini_api_key", lambda: "")


@pytest.fixture(autouse=True)
def tong_mon_chua_mo(monkeypatch):
    """Test cũ không phụ thuộc số liệu tông môn người dùng dán vào; test tông môn tự đặt số liệu riêng."""
    monkeypatch.setattr(tong_mon, "load", lambda: None)


@pytest.fixture(autouse=True)
def bi_canh_chua_mo(monkeypatch):
    """Như trên: test bí cảnh tự đặt số liệu riêng."""
    monkeypatch.setattr(bi_canh, "load", lambda: None)


@pytest.fixture(autouse=True)
def the_gioi_chua_mo(monkeypatch):
    monkeypatch.setattr(the_gioi, "load", lambda: None)


@pytest.fixture(autouse=True)
def dai_bi_chua_mo(monkeypatch):
    """Như trên: test Đại Bỉ tự đặt số liệu riêng."""
    monkeypatch.setattr(dai_bi, "load", lambda: None)
