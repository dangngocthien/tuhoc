# TÌNH TRẠNG HIỆN TẠI

> **Đọc file này trước.** Nó ngắn và luôn phản ánh trạng thái thật của code.
> `KE_HOACH.md` là lộ trình dài (nhiều giai đoạn chưa làm), chỉ đọc khi cần biết kế hoạch tương lai.
> Cập nhật lần cuối: 2026-12-13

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
| `models.py` | `Task`, `Character`, `HoSo` (linh thạch, linh căn, tháng tu luyện), `CongPhapSoHuu`, `VatPhamSoHuu` (pháp bảo, phù, trận pháp, đan dược đang có), `TranPhap` (trận đang chạy ở Động Phủ, số tháng còn lại), `ChienDau` (lượt, dưỡng thương), `KeThu`, `TienTrinhSuKien` (tháng chờ sự kiện, sự kiện đang chờ, cơ duyên đã lấy, bảo hiểm đột phá) |
| `game/` | `cultivation.py` (tu vi, đột phá), `linh_can.py` (quay), `cong_phap.py` (đọc, kiểm tra), `chi_so.py`, `su_kien.py` (sự kiện, cơ duyên, đột phá), `combat.py` (đánh theo lượt, kẻ thù), `vat_pham.py` (pháp bảo, phù, trận pháp, đan dược, rơi đồ), `cau_hinh.py` (đọc và kiểm tra `data/chi_so/`) |
| `data/chi_so/*.json` | **Mọi con số chỉnh được** (tốc độ cảnh giới, linh căn, công pháp theo phẩm, sự kiện, đột phá...). Đọc `data/chi_so/README.md` để biết từng số nghĩa gì. Sai định dạng thì web không khởi động và báo rõ chỗ sai |
| `data/noi_dung/cong_phap/*.json` | Nội dung công pháp, mỗi phẩm một tệp (người dùng dán vào, do AI khác viết) |
| `data/noi_dung/su_kien/*.json` | Lời kể sự kiện: `thuong`, `tieu`, `trung`, `dai`, `thien`, `dot_pha` (không có con số). Thiếu tệp hay mục lỗi thì bỏ qua, game vẫn chạy |
| `data/noi_dung/chien_dau/*.json` | Địch (`dich.json`) và lời kể thắng thua (`loi_ke.json`) |
| `data/noi_dung/vat_pham/*.json` | Pháp bảo (kèm `buff`), phù lục, trận pháp (`tran_phap.json`), đan dược (`dan_duoc.json`) |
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

**Đã xong:** giai đoạn 1 đến 4, và trận pháp, đan dược (ngày 2026-12-12). Giai đoạn 1 và 2: linh căn gacha, công pháp và cửa hàng, linh thạch, bảng chỉ số, 9 cảnh giới × 9 tầng, đột phá bằng nút, thời gian tu luyện, hiệu ứng và âm thanh. Giai đoạn 3: sự kiện, cơ duyên, đột phá có xác suất. Giai đoạn 4: Lịch Luyện, kẻ thù cũ, pháp bảo, phù lục, Kho Đồ, rơi đồ; Phường Thị và Kho Đồ chia tab. Người dùng đã áp lên máy mình.

**Đã xác nhận (người dùng):** `pytest` sau giai đoạn 4; gọi Gemini thật bằng key của người dùng; nghe âm thanh; cân bằng số liệu sau khi dùng thật.

**Đã xác nhận (người dùng, 2026-12-12):** trận pháp, đan dược, dưỡng thương theo chênh lệch tầng, xáo thứ tự địch, 5a, 5b đã chạy `pytest` trên máy người dùng.

**Giai đoạn 5a (2026-12-12):** sự kiện hằng ngày 5 tháng, bỏ Đại/Thiên khỏi bốc thăm (Tiểu 69, Trung 31), bỏ Địa phẩm khỏi rơi ở Lịch Luyện. Chưa làm 5b trở đi; Phần 2 đã thiết kế trong `KE_HOACH.md`.

**Giai đoạn 5b (2026-12-12):** chức vị Tạp dịch và Ngoại môn, cống hiến, lượt tông môn, bản đồ `/ban-do` (vào bằng nút lá; Tiên Thành và Lịch Luyện mở từ bản đồ), Vụ Công Đường, lương và đan theo bậc, hệ số linh khí nơi ở, thu mua đồ, khảo hạch Ngoại môn (bia đá, biến cố quản sự, lôi đài), 3 NPC không API. Code ở `ban_do.py`, `game/tong_mon.py`, `game/khao_hach.py`, bảng mới `TongMon`.

**Đã xong (người dùng, 2026-12-12):** dán `tong_mon.json` và `chuong_1.json` theo `PROMPT_5B.md`, chạy `kiem_tra_tong_mon.py`. Claude không viết nội dung JSON. Nội dung sự kiện đã đủ (10, 8, 6, 5, 4, 8). Công pháp Phàm, Hoàng, Huyền, Địa đã đủ 21/21. Pháp bảo 44, phù 56.

**Đã làm thêm (sau giai đoạn 4):** gọi API viết lời kể kết quả cho đột phá và cơ duyên Đại, Thiên (cách B). Chưa đổi database, không lưu lời kể.

**Tiên Thành toàn màn hình (2026-12-15):** `/tu-tien/phuong-thi` là cảnh phố chợ (`nen.webp`), ba gian bấm được mở popup hàng (`?loai=cong_phap|phap_bao|tran_phap`, panel cũ giữ nguyên). Dân phố, mèo, chim đi lại và 3 tiểu thương chuyển động ở `static/tien_thanh.js` (dải khung ngang ở `static/hinh/tien_thanh/dai/`, tạo bằng `python xu_ly_hinh.py dai ...`; tọa độ `.tt-*` ở `static/canh.css`). 5 test lỗi trong `tests/test_app.py` là do thay đổi thông số.

**Chưa làm:** lịch sử sự kiện, tông môn từ Nội môn trở lên, NPC đầy đủ, ảnh nhân vật, Thiên phẩm. Xem `KE_HOACH.md`. **Đã bỏ hẳn:** phù tăng tỉ lệ đột phá.

## Quyết định đã chốt (đừng hỏi lại)

- Không có trần linh lực mỗi ngày; người dùng tự giới hạn bản thân.
- Linh lực = độ khó × 10 × hệ số linh căn × hệ số công pháp. Tu vi cần mỗi cảnh giới = điểm × 10 × hệ số chuẩn, chia 9 tầng (tầng sau gấp 1.12). `level` đếm từ 1 đến 81.
- Thời gian tu luyện không theo đồng hồ thật: 1 điểm độ khó = 1 tháng. Linh thạch = tổng điểm độ khó.
- Qua cảnh giới mới phải bấm Đột phá; phần tu vi dư được giữ.
- Hệ biến dị (Lôi, Băng...) sẽ tăng linh lực nhận được và sát thương. Khắc chế ngũ hành: khắc ×1.2, bị khắc ×0.8.
- Sự kiện: bắt đầu bằng dữ liệu viết sẵn; nếu dùng API thì chỉ để viết lời kể, code vẫn quyết định kết quả số liệu.
- Không phụ thuộc API (Gemini): hết token hoặc lỗi gọi thì vẫn dùng bình thường bằng dữ liệu viết sẵn; không gọi API cho việc vô bổ.
- Trang bị tối đa 2 pháp bảo và 1 phù. Pháp bảo khác hệ linh căn còn một nửa chỉ số, hệ Vô luôn đủ. Phù mất sau mỗi trận.
- Địa phẩm (pháp bảo, phù, trận pháp, đan dược) không bán và **không còn rơi ở Lịch Luyện** (`pham_roi_toi_da` = Huyền); sau này chỉ đến từ sự kiện thế giới, khảo hạch, Bảo Khố (Phần 2). Đồ Địa đã có trong Kho Đồ giữ nguyên. Pháp bảo rơi trùng thì đổi thành nửa giá linh thạch.
- Sự kiện hằng ngày (Động Phủ): cứ **5** tháng tu luyện (tính khi hấp thụ) có một sự kiện, chỉ một sự kiện chờ cùng lúc, chưa chọn thì vẫn nằm đó. 70% thường, 30% cơ duyên. Thưởng và phạt chỉ là tu vi và linh thạch, phạt không xuống dưới 0, không tụt tầng. Giữ nguyên mức thưởng dù chu kỳ ngắn lại (người dùng chốt).
- Cơ duyên hằng ngày chỉ còn 2 cấp (tỉ lệ rơi / lấy được): Tiểu 69/85, Trung 31/70. Tiểu và Trung lặp lại bằng biến thể. **Đại và Thiên (tỉ lệ rơi 0) là sự kiện thế giới của Phần 2**, chưa có chỗ kích hoạt nên hiện không xuất hiện; `dai.json`, `thien.json` giữ nguyên để dùng lại. Lựa chọn: Xông vào / Cẩn thận (dễ hơn 15%, nửa thưởng) / Rời đi. Cấp rơi trúng mà hết nội dung thì thành sự kiện thường (không còn luật rơi xuống cấp dưới).
- Đột phá đại cảnh giới có thể trượt: tỉ lệ 90, 82, 74, 66, 58, 50, 42, 35% (lên Trúc Cơ đến Độ Kiếp). Trượt mất 30% tu vi cần của tầng 9, mỗi lần trượt lần sau cộng 5% (cộng dồn, thành công thì về 0). Đột phá là sự kiện, không có sự kiện riêng sau đó.
- Việc đã xong vẫn xóa được. Việc đã xong không sửa được.
- Dưỡng thương khi thua theo chênh lệch tầng: 5 tháng khi bằng tầng, +1 tháng mỗi tầng địch hơn ta, −0.5 tháng mỗi tầng địch yếu hơn, tối thiểu 1, tối đa 24. Phù `don_than` vẫn giảm theo % sau đó.
- Thứ tự 4 địch ở Lịch Luyện bị xáo trộn (không còn xếp từ yếu đến mạnh); hạng và tỉ lệ rơi đồ vẫn theo sức thật, thứ tự giữ nguyên cho tới khi đánh một trận.
- Trận pháp: chỉ loại Tụ Linh (tăng linh lực hấp thụ), đặt ở Động Phủ từ Kho Đồ, mỗi lần một trận, hạn tính theo tháng tu luyện, hết hạn thì mất và phải mua lại. Có hệ như pháp bảo (khác hệ còn một nửa); trận Vô hệ yếu hơn (`vo_he_so`). Địa phẩm không bán, chỉ rơi.
- Đan dược: chỉ loại hồi phục, chỉ giảm số tháng dưỡng thương (không hồi lượt Lịch Luyện, không cộng tu vi, không hỗ trợ đột phá). Phàm 3, Hoàng 6, Huyền 12 tháng, Địa chữa khỏi hoàn toàn; Địa không bán, chỉ rơi. Giá khoảng 1.5 đến 2 lần số tháng đan tiết kiệm được.
- API (Gemini `gemini-3.5-flash-lite`, hạn mức 15 RPM / 250K TPM / 500 RPD): chỉ viết lời kể **sau khi code đã tính xong kết quả**; dùng cho đột phá đại cảnh giới và cơ duyên Đại, Thiên (Đại/Thiên sẽ là sự kiện thế giới); không dùng cho sự kiện thường, Tiểu, Trung, rời đi, Lịch Luyện. Gọi một lần, không thử lại; lỗi, quá giờ, bị cắt, có chữ số hay ký hiệu thì dùng lời viết sẵn. Không gửi tên việc. Key chỉ ở `.env`.
- Lời thoại NPC cốt lõi qua API: trần 300 lần gọi mỗi ngày (người dùng chốt); mốc gặp lần đầu, sau thăng chức, sau đột phá (nói khi gặp lại NPC ở chỗ đứng của họ); Đại Bỉ để sau.
- Phần 2 (thế giới mở): API chỉ cho nhân vật cốt lõi (từ 10 người), mỗi người có thẻ nhân vật và lời thoại dự phòng viết sẵn, chọn bằng nút chứ không gõ tự do; NPC thường không dùng API. Chưa làm.

## Quy ước khi sửa code

- Thay đổi tối thiểu, đúng yêu cầu; không refactor phần không liên quan.
- Logic game nằm trong `game/`, không import Flask. Nội dung chữ (công pháp, sự kiện...) nằm trong `data/noi_dung/`. **Con số chỉnh được nằm trong `data/chi_so/`, không viết cứng trong code.** Thêm con số mới thì thêm vào file ở đó, thêm kiểm tra trong `game/cau_hinh.py` và ghi chú vào `data/chi_so/README.md`.
- Trang học không được đọc hay ghi dữ liệu `Character`.
- Mỗi công thức mới phải có test trong `tests/`.
- Tên biến và chữ hiển thị dùng tiếng Việt (không dấu trong tên biến).
- Không ghi mật khẩu hay thông tin kết nối vào code; chỉ để trong `.env` (đã nằm trong `.gitignore`).

## Việc kế tiếp

Đang làm phần hình ảnh. Các việc trước ngày 2026-12-15 người dùng đã làm xong (chi tiết xem lịch sử git).

**Tàng Kinh Các 4 tầng (2026-12-15):** `?muc=tang_kinh&tang=1..4`, mỗi tầng một phẩm (Phàm, Hoàng, Huyền, Địa), chức cao vẫn vào được tầng dưới. Ảnh `static/hinh/canh/tang_kinh_N.webp` (8 bệ cùng vị trí); `_tang_kinh.html`, `static/tang_kinh.js`, cuối `static/canh.css`; `the_gioi.tang_kinh_cac`.

**Lịch Luyện (2026-12-16):** chọn 1 trong 3 vùng rồi bốc đối thủ, chỉ thấy dấu hiệu (có thể lừa); Đánh / Dò xét / Rút lui. Không còn chọn cảnh giới, kỳ, không còn danh sách báo thù: kẻ thù cũ (tối đa 3) 15% tự đụng lại. Luật ở `game/lich_luyen.py`, bảng mới `ChamMat`, trận phát lại bằng `chien_dau.js` (sprite địch `khung_dau/quai_{thu,chim,ran,linh}.png`, chưa có thì mượn `doi_thu_N`), chữ dấu hiệu `data/noi_dung/chien_dau/dau_hieu.json` (rỗng thì dùng chữ mặc định).

**Ảnh bản đồ (2026-12-15):** bản đồ tổng quan chạy toàn màn hình như Ngoại Môn (`.canh` + `.canh-stage`, ảnh `static/hinh/ban_do.webp`, 16:9); `.ban-do` nằm trong stage, nút `.noi` đặt theo % ảnh (toạ độ trong `ban_do.py` `NOI`, đã căn theo ảnh). Cổng bí cảnh (`CHO_CONG`) giữ nguyên.

**Phường Thị Chân Núi toàn màn hình (2026-12-16):** `/ban-do/phuong-thi` là cảnh thủy mặc (`static/hinh/canh/phuong_thi.webp`), ba gian bấm được: Vạn Bảo Lâu (phù lục), Bách Thảo Đường (đan dược), Quầy Thu Mua; bảng hàng nằm trong popup `?loai=phu|dan_duoc|thu_mua` (tách ra `_phuong_thi_hang.html`). Dân làng bóng mực đi lại ở `static/phuong_thi.js` (đi chéo theo bậc đá, ghé gian, gà đi quanh; dải khung ở `static/hinh/phuong_thi/dai/`); sương, khói, đèn lồng và đổi màu theo giờ thật ở cuối `static/canh.css` (`.pt-*`). Test `test_hai_shop_ban_hang_khac_nhau` đã sửa theo popup.

**Đóng dự án (2026-12-16):** Lịch Luyện toàn màn hình (3 vùng là 3 lối vào, chạm mặt và trận đấu dùng ảnh vùng; `tran.toi`, `tran.san` chỉnh độ tối và mặt đất), đủ 4 sprite `quai_*.png`. Dừng phát triển ở bản này.

**Nội Môn toàn màn hình (2026-12-16):** `/ban-do/noi-mon` là cảnh 4 công trình (`_noi_mon.html`, ảnh `noi_mon.webp`, `bao_kho.webp`, tọa độ `.nm-*` cuối `static/canh.css`): Bảo Khố; Bản Mệnh, Trấn Tông Điện mở ở Chân truyền; Cấm Địa mở ở Thánh tử (`MUC_CAN_BAC` trong `the_gioi.py`). Chân truyền, Thánh tử chỉ là chức vị: đã bỏ 2 điểm trên bản đồ, cốt truyện của họ hiện ở Nội Môn. Tàng Kinh Các chỉ còn vào từ Ngoại Môn.
