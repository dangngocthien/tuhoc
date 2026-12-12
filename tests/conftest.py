import pytest

import config
from game import tong_mon


@pytest.fixture(autouse=True)
def khong_goi_api_that(monkeypatch):
    """Test không bao giờ gọi Gemini thật, kể cả khi .env có key."""
    monkeypatch.setattr(config, "gemini_api_key", lambda: "")


@pytest.fixture(autouse=True)
def tong_mon_chua_mo(monkeypatch):
    """Test cũ không phụ thuộc số liệu tông môn người dùng dán vào; test tông môn tự đặt số liệu riêng."""
    monkeypatch.setattr(tong_mon, "load", lambda: None)
