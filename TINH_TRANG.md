# TÌNH TRẠNG HIỆN TẠI

> **Đọc file này trước.** Nó ngắn và luôn phản ánh trạng thái thật của code.
> `KE_HOACH.md` là lộ trình dài (nhiều giai đoạn chưa làm), chỉ đọc khi cần biết kế hoạch tương lai.
> Cập nhật lần cuối: 2026-12-11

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
pytest               # test dùng SQLite, không cần MariaDB, không bao giờ gọi API thật
```

Tùy chọn: điền `GEMINI_API_KEY` trong `.env` để đột phá và cơ duyên Đại/Thiên được viết lời kể riêng (model và cách dùng ở `data/chi_so/loi_ke_api.json`). Không có key thì game y như cũ. Lỗi API được ghi cảnh báo `loi_ke_api: ...` ra màn hình chạy `python app.py`.

Bảng tự tạo bằng `db.create_all()` (giai đoạn 2 chỉ thêm bảng mới, không cần xóa bảng cũ). **Chưa có migration**: nếu đổi cột trong `models.py`, phải `DROP TABLE` bảng cũ rồi chạy lại.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `app.py` | Toàn bộ route, hàm `create_app()` |
| `models.py` | `Task`, `Character`, `HoSo` (linh thạch, linh căn, tháng tu luyện), `CongPhapSoHuu`, `VatPhamSoHuu` (pháp bảo, phù đang có), `ChienDau` (lượt, dưỡng thương), `KeThu`, `TienTrinhSuKien` (tháng chờ sự kiện, sự kiện đang chờ, cơ duyên đã lấy, bảo hiểm đột phá) |
| `game/` | `cultivation.py` (tu vi, đột phá), `linh_can.py` (quay), `cong_phap.py` (đọc, kiểm tra), `chi_so.py`, `su_kien.py` (sự kiện, cơ duyên, đột phá), `combat.py` (đánh theo lượt, kẻ thù), `vat_pham.py` (pháp bảo, phù, rơi đồ), `cau_hinh.py` (đọc và kiểm tra `data/chi_so/`) |
| `data/chi_so/*.json` | **Mọi con số chỉnh được** (tốc độ cảnh giới, linh căn, công pháp theo phẩm, sự kiện, đột phá...). Đọc `data/chi_so/README.md` để biết từng số nghĩa gì. Sai định dạng thì web không khởi động và báo rõ chỗ sai |
| `data/noi_dung/cong_phap/*.json` | Nội dung công pháp, mỗi phẩm một tệp (người dùng dán vào, do AI khác viết) |
| `data/noi_dung/su_kien/*.json` | Lời kể sự kiện: `thuong`, `tieu`, `trung`, `dai`, `thien`, `dot_pha` (không có con số). Thiếu tệp hay mục lỗi thì bỏ qua, game vẫn chạy |
| `data/noi_dung/chien_dau/*.json` | Địch (`dich.json`) và lời kể thắng thua (`loi_ke.json`) |
| `data/noi_dung/vat_pham/*.json` | Pháp bảo (kèm `buff`) và phù lục |
| `game/loi_ke_api.py` | Nhờ Gemini viết lại lời kể kết quả (đột phá, cơ duyên Đại/Thiên); lỗi thì trả `None` để dùng lời viết sẵn. Chỉ dùng thư viện chuẩn |
| `kiem_tra_chi_so.py` | Kiểm tra mọi file trong `data/chi_so/` (khóa, khoảng giá trị, tỉ lệ cộng đủ 100, khớp giữa các file) |
| `kiem_tra_su_kien.py` | Đếm số mục và báo lỗi, trùng mã, thiếu biến thể trong `data/noi_dung/su_kien/` |
| `kiem_tra_cong_phap.py` | Báo mục thiếu, sai, trùng trong nội dung công pháp |
| `templates/`, `static/tu_tien.js`, `static/*.css` | Giao diện; hiệu ứng và âm thanh chỉ ở trang tu tiên |
| `templates/_tu_tien_main.html`, `templates/tu_tien_trang/` | Khung chung (thanh trạng thái, thanh tab) và 7 trang: Động Phủ, Đạo Thân, Linh Căn, Công Pháp, Phường Thị, Lịch Luyện, Kho Đồ |
| `static/vendor/`, `static/htmx.min.js` | Thư viện (GSAP, canvas-confetti, Howler, HTMX), **bỏ qua khi đọc** |
| `static/am_thanh/` | Âm thanh tự tổng hợp |
| `tests/` | Công thức, route, giai đoạn 2 |

## Trạng thái

**Đã xong:** giai đoạn 1 đến 4. Giai đoạn 1 và 2: linh căn gacha, công pháp và cửa hàng, linh thạch, bảng chỉ số, 9 cảnh giới × 9 tầng, đột phá bằng nút, thời gian tu luyện, hiệu ứng và âm thanh. Giai đoạn 3: sự kiện, cơ duyên, đột phá có xác suất. Giai đoạn 4: Lịch Luyện, kẻ thù cũ, pháp bảo, phù lục, Kho Đồ, rơi đồ; Phường Thị và Kho Đồ chia tab. Người dùng đã áp lên máy mình.

**Đã xác nhận (người dùng):** `pytest` sau giai đoạn 4.

**Chưa xác nhận:** gọi Gemini thật bằng key của người dùng (test chỉ dùng mock); nghe âm thanh; cân bằng số liệu sau khi dùng thật.

**Đang chờ:** không có. Nội dung sự kiện đã đủ (10, 8, 6, 5, 4, 8). Công pháp Phàm, Hoàng, Huyền, Địa đã đủ 21/21. Pháp bảo 44, phù 56.

**Đã làm thêm (sau giai đoạn 4):** gọi API viết lời kể kết quả cho đột phá và cơ duyên Đại, Thiên (cách B). Chưa đổi database, không lưu lời kể.

**Chưa làm:** lịch sử sự kiện, phù tăng tỉ lệ đột phá, trận pháp, đan dược, tông môn, NPC, ảnh nhân vật, Thiên phẩm. Xem `KE_HOACH.md`.

## Quyết định đã chốt (đừng hỏi lại)

- Không có trần linh lực mỗi ngày; người dùng tự giới hạn bản thân.
- Linh lực = độ khó × 10 × hệ số linh căn × hệ số công pháp. Tu vi cần mỗi cảnh giới = điểm × 10 × hệ số chuẩn, chia 9 tầng (tầng sau gấp 1.12). `level` đếm từ 1 đến 81.
- Thời gian tu luyện không theo đồng hồ thật: 1 điểm độ khó = 1 tháng. Linh thạch = tổng điểm độ khó.
- Qua cảnh giới mới phải bấm Đột phá; phần tu vi dư được giữ.
- Hệ biến dị (Lôi, Băng...) sẽ tăng linh lực nhận được và sát thương. Khắc chế ngũ hành: khắc ×1.2, bị khắc ×0.8.
- Sự kiện: bắt đầu bằng dữ liệu viết sẵn; nếu dùng API thì chỉ để viết lời kể, code vẫn quyết định kết quả số liệu.
- Không phụ thuộc API (Gemini): hết token hoặc lỗi gọi thì vẫn dùng bình thường bằng dữ liệu viết sẵn; không gọi API cho việc vô bổ.
- Bỏ đạo lữ.
- Trang bị tối đa 2 pháp bảo và 1 phù. Pháp bảo khác hệ linh căn còn một nửa chỉ số, hệ Vô luôn đủ. Phù mất sau mỗi trận.
- Địa phẩm (pháp bảo và phù) không bán, chỉ rơi khi thắng ở Lịch Luyện. Pháp bảo rơi trùng thì đổi thành nửa giá linh thạch.
- Sự kiện: cứ 10 tháng tu luyện (tính khi hấp thụ) có một sự kiện, chỉ một sự kiện chờ cùng lúc, chưa chọn thì vẫn nằm đó. 70% thường, 30% cơ duyên. Thưởng và phạt chỉ là tu vi và linh thạch, phạt không xuống dưới 0, không tụt tầng.
- Cơ duyên 4 cấp (tỉ lệ rơi / lấy được): Tiểu 60/85, Trung 27/70, Đại 10/45, Thiên 3/25. Đại và Thiên lấy được thì biến mất (trượt vẫn gặp lại), Tiểu và Trung lặp lại bằng biến thể. Hết Đại hoặc Thiên thì rơi xuống cấp dưới. Lựa chọn: Xông vào / Cẩn thận (dễ hơn 15%, nửa thưởng) / Rời đi.
- Đột phá đại cảnh giới có thể trượt: tỉ lệ 90, 82, 74, 66, 58, 50, 42, 35% (lên Trúc Cơ đến Độ Kiếp). Trượt mất 30% tu vi cần của tầng 9, mỗi lần trượt lần sau cộng 5% (cộng dồn, thành công thì về 0). Đột phá là sự kiện, không có sự kiện riêng sau đó.
- Việc đã xong vẫn xóa được. Việc đã xong không sửa được.
- API (Gemini `gemini-3.5-flash-lite`, hạn mức 15 RPM / 250K TPM / 500 RPD): chỉ viết lời kể **sau khi code đã tính xong kết quả**; dùng cho đột phá đại cảnh giới và cơ duyên Đại, Thiên; không dùng cho sự kiện thường, Tiểu, Trung, rời đi, Lịch Luyện. Gọi một lần, không thử lại; lỗi, quá giờ, bị cắt, có chữ số hay ký hiệu thì dùng lời viết sẵn. Không gửi tên việc. Key chỉ ở `.env`.
- Phần 2 (thế giới mở): API chỉ cho nhân vật cốt lõi (từ 10 người), mỗi người có thẻ nhân vật và lời thoại dự phòng viết sẵn, chọn bằng nút chứ không gõ tự do; NPC thường không dùng API. Chưa làm.

## Quy ước khi sửa code

- Thay đổi tối thiểu, đúng yêu cầu; không refactor phần không liên quan.
- Logic game nằm trong `game/`, không import Flask. Nội dung chữ (công pháp, sự kiện...) nằm trong `data/noi_dung/`. **Con số chỉnh được nằm trong `data/chi_so/`, không viết cứng trong code.** Thêm con số mới thì thêm vào file ở đó, thêm kiểm tra trong `game/cau_hinh.py` và ghi chú vào `data/chi_so/README.md`.
- Trang học không được đọc hay ghi dữ liệu `Character`.
- Mỗi công thức mới phải có test trong `tests/`.
- Tên biến và chữ hiển thị dùng tiếng Việt (không dấu trong tên biến).
- Không ghi mật khẩu hay thông tin kết nối vào code; chỉ để trong `.env` (đã nằm trong `.gitignore`).

## Việc kế tiếp

1. Dùng thật khoảng một tuần rồi chỉnh số liệu trong `data/chi_so/` (xem README ở đó), chạy `python kiem_tra_chi_so.py`.
2. Phù Né, Tỉ lệ chí mạng, Sát thương chí mạng đã đổi sang **cộng thẳng** (`CONG_THANG` trong `game/vat_pham.py`), dùng chung số `tang` trong `vat_pham.json`. Lưu ý: phù Sát thương chí mạng yếu đi chút (Địa: 210% thành 190%) vì chỉ số gốc 150 vốn đã lớn; cần thì bỏ nó khỏi `CONG_THANG` hoặc chỉnh số.
3. Chạy thử Gemini thật: điền `GEMINI_API_KEY`, đột phá hoặc gặp cơ duyên Đại/Thiên, xem log có cảnh báo `loi_ke_api` không (nếu 400 vì `muc_suy_nghi` thì để `""`).

Lịch Luyện: không hiện tỉ lệ thắng; địch hiện tu vi và hệ, linh căn ẩn; thua thì kết thù (tối đa 3).
