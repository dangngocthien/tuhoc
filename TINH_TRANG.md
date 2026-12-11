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

Bảng tự tạo bằng `db.create_all()` (giai đoạn 2 chỉ thêm bảng mới, không cần xóa bảng cũ). **Chưa có migration**: nếu đổi cột trong `models.py`, phải `DROP TABLE` bảng cũ rồi chạy lại.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `app.py` | Toàn bộ route, hàm `create_app()` |
| `models.py` | `Task`, `Character`, `HoSo` (linh thạch, linh căn, tháng tu luyện), `CongPhapSoHuu` |
| `game/` | `cultivation.py` (tu vi, đột phá), `linh_can.py` (quay), `cong_phap.py` (đọc, kiểm tra), `chi_so.py` |
| `data/realms.json` | 9 cảnh giới, điểm độ khó và hệ số chuẩn mỗi cảnh giới (chỉnh tốc độ ở đây) |
| `data/roots.json`, `data/stats.json` | Tỉ lệ quay linh căn, giá quay; bảng chỉ số |
| `data/cong_phap/*.json` | Nội dung công pháp, mỗi phẩm một tệp (người dùng dán vào, do AI khác viết) |
| `kiem_tra_cong_phap.py` | Báo mục thiếu, sai, trùng trong nội dung công pháp |
| `templates/`, `static/tu_tien.js`, `static/*.css` | Giao diện; hiệu ứng và âm thanh chỉ ở trang tu tiên |
| `templates/_tu_tien_main.html`, `templates/tu_tien_trang/` | Khung chung (thanh trạng thái, thanh tab) và 5 trang: Động Phủ, Đạo Thân, Linh Căn, Công Pháp, Phường Thị |
| `static/vendor/`, `static/htmx.min.js` | Thư viện (GSAP, canvas-confetti, Howler, HTMX), **bỏ qua khi đọc** |
| `static/am_thanh/` | Âm thanh tự tổng hợp |
| `tests/` | Công thức, route, giai đoạn 2 |

## Trạng thái

**Đã xong (38 test qua):** Giai đoạn 1 và 2: linh căn gacha, công pháp và cửa hàng, linh thạch, bảng chỉ số, 9 cảnh giới × 9 tầng, đột phá bằng nút, thời gian tu luyện, hiệu ứng và âm thanh. Đã chạy thử trên MariaDB trong môi trường của Claude, kể cả nâng cấp từ bảng cũ.

**Chưa xác nhận:** chạy trên máy người dùng; nghe âm thanh; cân bằng số liệu sau khi dùng thật.

**Đang chờ:** nội dung công pháp (Phàm đã đủ 21; Hoàng, Huyền, Địa còn trống).

**Chưa làm:** sự kiện, chiến đấu, trang bị, tông môn, NPC, ảnh nhân vật, Thiên phẩm. Xem `KE_HOACH.md`.

## Quyết định đã chốt (đừng hỏi lại)

- Không có trần linh lực mỗi ngày; người dùng tự giới hạn bản thân.
- Linh lực = độ khó × 10 × hệ số linh căn × hệ số công pháp. Tu vi cần mỗi cảnh giới = điểm × 10 × hệ số chuẩn, chia 9 tầng (tầng sau gấp 1.12). `level` đếm từ 1 đến 81.
- Thời gian tu luyện không theo đồng hồ thật: 1 điểm độ khó = 1 tháng. Linh thạch = tổng điểm độ khó.
- Qua cảnh giới mới phải bấm Đột phá; phần tu vi dư được giữ.
- Hệ biến dị (Lôi, Băng...) sẽ tăng linh lực nhận được và sát thương. Khắc chế ngũ hành: khắc ×1.2, bị khắc ×0.8.
- Sự kiện: bắt đầu bằng dữ liệu viết sẵn; nếu dùng API thì chỉ để viết lời kể, code vẫn quyết định kết quả số liệu.
- Không phụ thuộc API (Gemini): hết token hoặc lỗi gọi thì vẫn dùng bình thường bằng dữ liệu viết sẵn; không gọi API cho việc vô bổ.
- Bỏ đạo lữ.
- Việc đã xong vẫn xóa được. Việc đã xong không sửa được.

## Quy ước khi sửa code

- Thay đổi tối thiểu, đúng yêu cầu; không refactor phần không liên quan.
- Logic game nằm trong `game/`, không import Flask. Nội dung game (công pháp, sự kiện...) nằm trong `data/*.json`.
- Trang học không được đọc hay ghi dữ liệu `Character`.
- Mỗi công thức mới phải có test trong `tests/`.
- Tên biến và chữ hiển thị dùng tiếng Việt (không dấu trong tên biến).
- Không ghi mật khẩu hay thông tin kết nối vào code; chỉ để trong `.env` (đã nằm trong `.gitignore`).

## Việc kế tiếp

1. Người dùng dán nội dung công pháp, chạy `python kiem_tra_cong_phap.py`.
2. Dùng thật khoảng một tuần rồi chỉnh tốc độ trong `data/realms.json`.
3. Giai đoạn 3: sự kiện.
