"""Cấu hình kết nối MariaDB, đọc từ file .env (hoặc biến môi trường)."""
import os

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()


def database_uri():
    url = URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "tuhoc"),
        query={"charset": "utf8mb4"},
    )
    return url.render_as_string(hide_password=False)


def gemini_api_key():
    """Key Gemini để viết lời kể; rỗng thì game dùng lời kể viết sẵn."""
    return os.getenv("GEMINI_API_KEY", "").strip()
