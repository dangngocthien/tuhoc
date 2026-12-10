# TÌNH TRẠNG HIỆN TẠI

> **Đọc file này trước.** Nó ngắn và luôn phản ánh trạng thái thật của code.
> `KE_HOACH.md` là lộ trình dài (nhiều giai đoạn chưa làm), chỉ đọc khi cần biết kế hoạch tương lai.
> Cập nhật lần cuối: 2026-12-10

## Dự án là gì

Web **chạy local, một người dùng**, để tự học kết hợp game tu tiên (chữ, không ảnh).
Có **2 trang tách biệt, 2 giao diện khác nhau**:

- **Trang học** `/`: danh sách việc cần làm, giống Google Tasks. Không có gì về game.
- **Trang tu tiên** `/tu-tien`: nhân vật, cảnh giới, tu vi. Không hiện tên việc.

Cầu nối duy nhất: việc đã xong thành **linh lực chờ hấp thụ** (độ khó × 10). Người chơi bấm "Hấp thụ linh lực" ở trang tu tiên thì cộng vào tu vi. Trang học không bao giờ ghi vào dữ liệu nhân vật.

## Công nghệ

Python + Flask, Flask-SQLAlchemy, PyMySQL, MariaDB (database `tuhoc`, cổng 3306), Jinja2 + HTMX (file có sẵn trong `static/`, không cần mạng). Không có build frontend.

## Chạy

```
pip install -r requirements.txt
# sao chép .env.example thành .env rồi điền DB_PASSWORD
python app.py        # mở http://127.0.0.1:5000
pytest               # test dùng SQLite, không cần MariaDB
```

Bảng tự tạo bằng `db.create_all()`. **Chưa có migration**: nếu đổi cột trong `models.py`, phải `DROP TABLE` bảng cũ rồi chạy lại.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `app.py` | Toàn bộ route (trang học + trang tu tiên), hàm `create_app()` |
| `models.py` | `Task` (việc), `Character` (một dòng duy nhất, id=1) |
| `game/cultivation.py` | Logic game thuần Python, không phụ thuộc Flask: công thức tu vi, linh lực, lên tầng |
| `data/realms.json` | Danh sách cảnh giới và số tầng. Thêm cảnh giới chỉ cần sửa file này |
| `templates/hoc*.html`, `_hoc_*.html` | Trang học (`_hoc_main.html` là phần HTMX đổi từng mảng) |
| `templates/tu_tien.html`, `_tu_tien_main.html` | Trang tu tiên |
| `static/hoc.css`, `static/tu_tien.css` | CSS riêng của mỗi trang |
| `static/htmx.min.js` | Thư viện, **bỏ qua khi đọc** |
| `tests/` | `test_cultivation.py` (công thức), `test_app.py` (route, 2 trang) |

## Trạng thái

**Đã xong (code + 23 test qua):** Giai đoạn 1 gồm thêm/sửa/xóa/hoàn thành việc, hấp thụ linh lực, tu vi, lên tầng tự động qua 4 cảnh giới (mỗi cảnh giới 9 tầng), giao diện 2 trang.

**Chưa xác nhận:** chạy thật trên MariaDB của người dùng và xem giao diện trên trình duyệt (người viết code chưa có trình duyệt để chụp thử). Chưa có phản hồi về giao diện.

**Chưa làm:** linh căn, công pháp, cửa hàng, sự kiện, chiến đấu, trang bị, tông môn, NPC, ảnh nhân vật. Xem `KE_HOACH.md`.

## Quyết định đã chốt (đừng hỏi lại)

- Không có trần linh lực mỗi ngày; người dùng tự giới hạn bản thân.
- Công thức: linh lực = độ khó (1-5) × 10; tu vi cần lên tầng kế = `100 × 1.3^(level-1)`. `level` đếm từ 1, xuyên suốt các cảnh giới.
- Hệ biến dị (Lôi, Băng...) sẽ tăng linh lực nhận được và sát thương. Khắc chế ngũ hành: khắc ×1.2, bị khắc ×0.8.
- Sự kiện: bắt đầu bằng dữ liệu viết sẵn; nếu dùng API thì chỉ để viết lời kể, code vẫn quyết định kết quả số liệu.
- Việc đã xong vẫn xóa được. Việc đã xong không sửa được.

## Quy ước khi sửa code

- Thay đổi tối thiểu, đúng yêu cầu; không refactor phần không liên quan.
- Logic game nằm trong `game/`, không import Flask. Nội dung game (công pháp, sự kiện...) nằm trong `data/*.json`.
- Trang học không được đọc hay ghi dữ liệu `Character`.
- Mỗi công thức mới phải có test trong `tests/`.
- Tên biến và chữ hiển thị dùng tiếng Việt (không dấu trong tên biến).
- Không ghi mật khẩu hay thông tin kết nối vào code; chỉ để trong `.env` (đã nằm trong `.gitignore`).

## Việc kế tiếp

1. Người dùng chạy thử trên MariaDB, xem giao diện, báo lỗi hoặc chỉnh.
2. Giai đoạn 2: linh căn, công pháp (hợp hệ thì tăng linh lực), cửa hàng.
