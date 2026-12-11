import pytest

import config


@pytest.fixture(autouse=True)
def khong_goi_api_that(monkeypatch):
    """Test không bao giờ gọi Gemini thật, kể cả khi .env có key."""
    monkeypatch.setattr(config, "gemini_api_key", lambda: "")
