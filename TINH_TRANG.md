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

**Phát lại trận Diễn Võ Trường (2026-12-14), code xong, chờ xem trên trình duyệt:** `combat.danh(..., nhat_ky)` ghi từng đòn (không đổi kết quả/cân bằng); route `/ban-do/dien-vo` gửi nhật ký qua `#tran-dau`; `static/chien_dau.js` + `chien_dau.css` phát lại toàn màn hình (~10–15 giây, có Bỏ qua). Chiêu theo hệ tự vẽ bằng pixelfx ở `static/pixelfx/fx/dien_vo/chieu.js` (chí mạng = Vạn Kiếm Quy Tông). Các trận khác (Lịch Luyện, Nhiệm Vụ, kịch bản, Đại Bỉ) chưa nối, dùng lại được. Đã sửa lỗi cú pháp ở `static/tu_tien.js` (cả file không chạy).
Nhân vật trong trận có động tác thật: `static/hinh/khung_dau/{ta,doi_thu_1..4}.png` (6 khung: thủ thế, lấy đà, đánh, thu chiêu, trúng đòn, gục), cắt từ bảng Gemini bằng `python xu_ly_hinh.py khung ...`. Cảnh lôi đài vẫn dùng ảnh tĩnh cũ.
Âm thanh trận: `static/am_thanh/tran/*.wav`, tổng hợp bằng `python tao_am_thanh.py` (mỗi chiêu một tệp, khớp giây trúng đòn); chép đè cùng tên nếu muốn dùng tiếng khác.

**Đồng môn có tên (2026-12-14), code xong, chờ dán nội dung:** `data/noi_dung/tong_mon/dong_mon.json` (đang rỗng, danh sách đệ tử: ma, ten, he, vu_khi, level, tu_chat, phap_bao, cong_phap...; prompt viết nội dung đã đưa trong chat). Diễn Võ Trường lấy 3 người có tầng gần `level người chơi + chenh_tang` nhất (tầng = `level` + tháng tu luyện / `thang_moi_tang` của tư chất, bảng ở `dai_bi.json`), đấu đúng tầng và hệ đó; file rỗng hoặc dưới 3 người thì dùng tên chung như cũ. Sprite theo `vu_khi`. Kiểm tra: `python kiem_tra_tong_mon.py`. Code: `game/tong_mon.py` (`load_dong_mon`), `game/the_gioi.py` (`chon_dong_mon`), `the_gioi.py`. Sau này dùng lại cho Đại Bỉ.

**Cảnh Diễn Võ Trường (2026-12-14), code xong, chờ xem trên trình duyệt:** `/ban-do/ngoai-mon?muc=dien_vo` là cảnh toàn màn hình (`static/hinh/canh/dien_vo_truong.webp`), 3 đối thủ (mỗi mức một người) đứng trên lôi đài bằng sprite ngẫu nhiên trong 4 mẫu (`static/hinh/doi_thu/doi_thu_1..4.png`); bấm một người thì hiện thẻ tên, tầng, hệ, thưởng và nút Đấu. Đối thủ bốc trước theo (tháng tu luyện, lượt) bằng `game/the_gioi.chon_doi_thu`, đấu đúng người đang hiện. Thắng có hiệu ứng `co_duyen` (pháo giấy + âm thanh). Code: `the_gioi.py` (`doi_thu_dien_vo`), `_canh.html`, `static/canh.css`, `static/canh.js`. `pytest`: 268 qua, 9 skip, 5 lỗi cũ ở `test_app.py`.

**Căn giữa nội dung sau khi bỏ header (2026-12-14), chờ xem trên trình duyệt:** `main` trong `static/tu_tien.css` thành cột flex cao tối thiểu 100vh, `.screen` có `margin-block: auto` để khung nằm giữa màn hình.

**Bỏ header, tách số liệu (2026-12-14), code xong, chờ xem trên trình duyệt:** `tu_tien.html` không còn header "Học Đạo"; nút Âm thanh và Về trang học chuyển vào tab mới **Cài Đặt** (`/tu-tien/cai-dat`, `templates/tu_tien_trang/cai_dat.html`, icon `tab_cai_dat.png` sinh bằng `tao_bieu_tuong.py`). Thanh `.hud` bị bỏ; thay bằng ô `.so-lieu` ở góc phải trên (`templates/_tu_tien_main.html`), chỉ hiện ở trang cần: tu vi + cảnh giới ở Động Phủ và Đạo Thân; linh thạch ở Linh Căn, Công Pháp, Kho Đồ, Tiên Thành, Phường Thị tông môn; thời gian ở Động Phủ và Lịch Luyện. Màn nhỏ hơn 1100px thì ô nằm trong dòng chảy trang. Nút Âm thanh dùng ủy quyền sự kiện (`static/tu_tien.js`). Đã bỏ CSS `.top`/`.hud` mồ côi; `PX.nui` trong `static/pixel.js` không còn chỗ dùng (chưa xóa). `pytest`: 267 qua, 9 skip, 5 lỗi cũ ở `test_app.py`.

**Cảnh toàn màn hình Ngoại Môn (2026-12-14), code xong, chờ xem trên trình duyệt:** `/ban-do/ngoai-mon` giờ mở cảnh tổng quan (ảnh `static/hinh/canh/ngoai_mon.webp`) với 3 vùng bấm; `?muc=nhiem_vu` là cảnh Nhiệm Vụ Đường, bấm bảng thì popup toàn màn hình (nền `bang_nhiem_vu.webp`), mỗi tờ giấy là một nhiệm vụ, bấm tờ để xem rồi nhận. Diễn Võ Trường và Tàng Kinh Các vẫn là trang tab cũ (chưa làm cảnh riêng), có nút ← Ngoại Môn để quay về. Code: `templates/tu_tien_trang/_canh.html`, `static/canh.css` (tọa độ vùng bấm theo %), `static/canh.js`; `the_gioi.py` (Ngoại Môn không còn mặc định vào Nhiệm Vụ Đường). **Lời thoại NPC đã bị ẩn khỏi bản đồ** và `context()` ở `ban_do.py` không còn gọi `chot_loi_thoai` (để khỏi tốn lượt API và khỏi đánh dấu mất lời sau đột phá); Cảnh chiếm trọn màn hình (`.canh` fixed, ảnh phủ kín kiểu cover, thanh tab nằm đè lên); số cống hiến/lượt ở góc phải, kết quả hiện dạng hộp nổi có nút Đóng. 9 test về lời thoại trên bản đồ được `skip` (xem lý do trong test), khôi phục khi làm lại hội thoại NPC. `pytest`: 266 qua, 9 skip, 5 lỗi cũ ở `test_app.py`.

**Giao diện pixel toàn bộ (2026-12-13), code xong, chờ người dùng xem trên trình duyệt:** cả trang học và trang tu tiên dùng chung lớp `static/pixel.css` (nạp SAU `hoc.css` / `tu_tien.css`, chỉ ghi đè hình thức) và `static/pixel.js` (vẽ lá, mây, núi bằng canvas nhỏ). Font `static/fonts/VT323.woff2` (có đủ dấu tiếng Việt, chạy offline; Pixelify Sans và Jersey thiếu dấu nên không dùng). Quy ước: đơn vị `--px` (3px), không bo góc, không bóng mờ, không gradient mượt, không emoji; chuyển động theo bước (`steps`), nút có 3 trạng thái. Biểu tượng pixel vẽ bằng `python tao_bieu_tuong.py` (ra `static/hinh/bt/`); chữ Hán ở thanh tab và emoji đã thay bằng ảnh. Lá chuyển cảnh, mây, pháo giấy đều chạy theo bước pixel. Còn lại không pixel: hộp xác nhận của trình duyệt (`hx-confirm`) và mũi tên trong vài điều khiển hệ thống; ảnh Gemini giữ nguyên (không ép `pixelated`). `pytest` có 5 test lỗi cả trước lẫn sau đợt này (xem lại số liệu trong test, không liên quan giao diện).

**Hình ảnh pixel (2026-12-13), đang làm dần cho web full pixel:** ảnh do Gemini vẽ ("pixel giả" chấp nhận được), xử lý bằng `xu_ly_hinh.py` (ngoài web, cần pillow, numpy, opencv-python-headless; xóa dấu sao Gemini, tách nền magenta, cắt bảng biểu tượng). Đã gắn: cảnh Động Phủ + nhân vật (`static/hinh/dong_phu_nen.webp`, `nhan_vat.png`, dùng chung mọi chức vị) và 10 biểu tượng hệ (`static/hinh/he/*.png`, macro `icon_he` trong `templates/macros.html`) ở Linh Căn và thẻ công pháp. `static/hinh/dong_phu.png` cũ không còn dùng. Chưa làm: nền các địa điểm bản đồ, NPC, kẻ thù, biểu tượng pháp bảo/phù.

**Kiểm tra cân bằng (2026-12-13):** `python mo_phong_can_bang.py` mô phỏng người học ngẫu nhiên 1 đến 10 độ khó mỗi ngày cho tới Thánh tử, dùng hàm thật trong `game/`, in báo cáo khoảng 40 dòng để dán cho AI khác nhận xét (giả định ghi ở đầu file, đổi bằng `--ngay-min`, `--ngay-max`, `--ti-le-kich-ban`, `--so-lan`, `--seed`). Không có pháp bảo, phù, trận, đan; kịch bản Nội môn trở lên chỉ tính xác suất đậu.

**5f-1 và 5f-2 xong (2026-12-13); người dùng đã dán `dai_bi.json`, `loi_ke.json`, `vo_danh.json` theo `PROMPT_5F.md` và chạy thử.** Tông Môn Đại Bỉ (hướng A, code riêng): `game/dai_bi.py` (bảng, vòng, thưởng, thuần Python), `dai_bi_chay.py` (mở kỳ, chạy vòng, lưu), bảng mới `DaiBiKy`. Mỗi `chu_ky` tháng tu luyện (60) mở một kỳ khi hấp thụ; bảng 16 người: NPC lõi (tầng gốc + tháng/tư chất, cố định theo kỳ), đệ tử vô danh, người chơi. Vòng 1 đo bia (nửa trên qua), vòng 2 và 3 đấu loại trực tiếp; trận người chơi là `combat.dau_tap` (thua không thương, không kết thù, không tốn lượt), trận NPC tính theo chênh tầng. Từ Ngoại môn trở lên được dự (popup dùng chung, lượt lưu ở `KichBanDangChay` ma `dai_bi`, `kich_ban_chay.py` chuyển sang `app.kich_ban_rieng`); Tạp dịch chỉ xem. Bảng xếp hạng kỳ gần nhất ở Khảo Hạch Đài. Số liệu `data/chi_so/dai_bi.json` (trống = chưa mở), chữ `data/noi_dung/dai_bi/`. 
**5f-3 xong (2026-12-13); người dùng đã dán 3 khóa `dai_bi_truoc`, `dai_bi_ta_thang`, `dai_bi_ta_thua` vào `loi` của 12 NPC theo `PROMPT_5F3.md` và chạy thử.** Khi người chơi đấu NPC lõi ở vòng đấu loại, NPC nói trước trận và sau trận (thắng hay thua). Dùng lại `LoiThoaiNpc` và `chot_loi_thoai` của 5e-4 (`app.chot_loi_thoai`, mục NPC có thêm khóa `khoa` = số kỳ): mỗi (NPC, mốc, kỳ) gọi API một lần, lỗi hay tắt API thì dùng lời viết sẵn, NPC không có lời thì im. Đệ tử vô danh không nói. Không đổi bảng.

**5e-4 xong (2026-12-13), người dùng đã chạy thử với key thật.** API viết lời thoại NPC cốt lõi (12 người) ở 3 mốc: `gap_lan_dau`, `sau_thang_chuc`, `sau_dot_pha` (Đại Bỉ chưa có chỗ kích hoạt nên để sau). Mỗi (NPC, mốc, khoa) gọi API **một lần** rồi lưu ở bảng mới `LoiThoaiNpc` (khoa = bậc chức vị hoặc cảnh giới); lỗi thì lưu rỗng và dùng lời viết sẵn, không thử lại. Trần `loi_thoai_tran_ngay` = 300 lần gọi mỗi ngày (kể cả lần lỗi), hết thì dùng lời viết sẵn; `loi_thoai_so_cau_nho` = 3 câu gần nhất của NPC đưa vào lời nhắc. `sau_dot_pha` là khóa tùy chọn trong `loi` của `npc.json` (không có thì bỏ qua mốc); đột phá thành công đánh dấu (`ma_npc="*"`), NPC nói lời đó một lần ở chỗ đứng của họ rồi trở lại lời thường. Code: `game/loi_ke_api.py` (`dung_prompt_npc`, `viet_npc`), `game/tong_mon.py` (`npc_hien` trả `moc`, `the`), `ban_do.py` (`chot_loi_thoai`), `app.py` (`dot_pha`). 261 test qua trên máy Claude. Cần dán thêm `loi.sau_dot_pha` cho 12 NPC.

**5e-1, 5e-2, 5e-3 xong (2026-12-13), người dùng đã dán nội dung theo `PROMPT_5E.md` và chạy thử.** 12 NPC cốt lõi không có độ thân thiết (chỉ nhân vật nữ ở cuối dự án, `KE_HOACH.md` mục 15). NPC chương 2 đến 4: `data/noi_dung/tong_mon/npc.json` (danh sách, có `chuong`, `vai`, `loi.gap_lan_dau`, `loi.sau_thang_chuc`); đứng ở Ngoại Môn, Nội Môn, Chân Truyền Phong, hiện từ bậc thứ chương; kiểm tra bằng `python kiem_tra_tong_mon.py`. Cốt truyện nhân vật: khóa tùy chọn `cot_truyen` trong `the_gioi.json` (loại `thang_nguoi`, `thang_so`, `gap_npc`), kịch bản `cot_truyen_01..06`, nút hiện ở địa điểm `noi`, không tốn lượt, xem xong thì ghi vào `da_lay`. Kẻ thù tái xuất: khóa tùy chọn `tai_xuat` (`them_tang`); khảo hạch Nội môn, Chân truyền, Thánh tử kết thúc (đạt hay không) thì phản diện của chương thành `KeThu`. Code ở `game/tong_mon.py` (`npc_hien`, `load_npc`), `game/the_gioi.py` (`cot_truyen_mo`), `the_gioi.py` (`/ban-do/cot-truyen/<ma>`), `ban_do.py` (`ke_thu_tai_xuat`). Chưa làm: chương 1 chưa tái xuất Triệu Hắc (chương 1 chạy engine cũ). 249 test qua trên máy Claude.

**5d-3 và 5d-4 xong (2026-12-13), người dùng đã dán số liệu theo `PROMPT_5D2.md`.** Khảo hạch Thánh tử chạy bằng engine kịch bản (không code mới; cần `bac.thanh_tu`, `khao_hach.thanh_tu`, kịch bản `khao_hach_thanh_tu`). Địa điểm Thiên dùng chung cơ chế Đại: mã `thien_01..04` trong `dia_diem.moc`, kịch bản `dia_diem_thien_XX`, thưởng pháp bảo Địa. Cấm Địa Tổ Sư: mục riêng ở Thánh Tử Điện, mã `cam_dia` trong `dia_diem.moc`, kịch bản `dia_diem_cam_dia`, tốn 1 lượt Lịch Luyện, thắng thì mất hẳn, thua thì ẩn 1 đến 24 tháng. Thêm kiểm tra: `khao_hach.X` phải có `bac.X`. 233 test qua trên máy Claude. Thánh tử chưa có quyền khác (điều động trưởng lão, ngoại giao, kế vị để sau cùng). 5d đã xong về code.

**5d-1 và 5d-2 (đã đè lên máy người dùng 2026-12-13, đã dán JSON).** Khảo hạch Chân truyền dùng engine kịch bản có sẵn (không code mới): chỉ cần `bac.chan_truyen`, `khao_hach.chan_truyen` trong `tong_mon.json` và kịch bản `khao_hach_chan_truyen` (tệp rỗng đã tạo). Đồ Chân truyền: khóa tùy chọn `chan_truyen` trong `the_gioi.json` (Bảo Khố có Địa, Tàng Kinh Các, pháp bảo bản mệnh chọn một lần không đeo/bán được, mạnh lên theo cảnh giới; Trấn Tông Chi Bảo mượn theo tháng, không chiếm ô trang bị). Phù loại `ho_menh` (Địa): thua thì không bị thương, không kết thù. Code: `game/chan_truyen.py`, bảng mới `TienTrinhChanTruyen`, mục Bản Mệnh và Trấn Tông Điện ở `/ban-do/chan-truyen`. Số liệu và nội dung theo `PROMPT_5D.md`. 228 test qua trên máy Claude. Chưa làm: 5d-3 (Thánh tử), 5d-4 (địa điểm Thiên).

**Đại cơ duyên nhiều vòng (2026-12-13), code xong, chờ chạy thử:** địa điểm là kịch bản `dia_diem_dai_XX` (dán nội dung theo `PROMPT_DIA_DIEM.md`, tệp trống thì không hiện). Địch theo tầng mốc; thua boss hoặc thua hai trận là thất bại, ẩn 1–24 tháng tu luyện (bảng mới `ChoDiaDiem`); thắng thì mất hẳn, nhận pháp bảo Địa. Bỏ quay tỉ lệ và lời kể Gemini ở địa điểm Đại. Thiên để 5d. 216 test qua trên máy Claude.

0000. **5c-2 code xong (2026-12-13), chờ người dùng chạy thử.** Ngoại Môn: Nhiệm Vụ Đường (thua thì dưỡng thương), Diễn Võ Trường (thua không mất gì), Tàng Kinh Các; Nội Môn: Bảo Khố, Tàng Kinh Các (đổi bằng cống hiến khả dụng, không có Địa phẩm; Tiên Thành giữ nguyên). Địa điểm Đại trên bản đồ (tốn 1 lượt Lịch Luyện, thưởng pháp bảo). Code ở `the_gioi.py`, `game/the_gioi.py`, bảng mới `TienTrinhTheGioi` (danh tiếng, đã thắng ai, `da_lay` chuyển từ `TienTrinhSuKien`, cột cũ không dùng nữa). Danh tiếng chưa dùng vào đâu. Số liệu theo `PROMPT_5C2.md`; để trống thì chưa mở. 213 test qua trên máy Claude.
000. **5c-1 code xong (2026-12-12), chờ người dùng chạy thử.** Khảo hạch Nội môn: tự mở popup khi tới kỳ và đủ điều kiện (`khao_hach.noi_mon.kich_ban`), `dat`/`dat_top` thì lên Nội môn. Bí cảnh: `game/bi_canh.py`, bảng mới `CongBiCanh`, cổng trên bản đồ, vào tốn 1 lượt **Lịch Luyện**, đang dưỡng thương thì không vào được, chỉ mở kịch bản đúng cảnh giới (mới có Luyện Khí). Số liệu người dùng dán theo `PROMPT_5C_SO.md`; để trống thì chưa mở. 207 test qua trên máy Claude. Ghi chú bên dưới về 5c-1 là lịch sử.
00. **5c-1 (lịch sử).** Đã chốt: khảo hạch bắt buộc theo kỳ (popup toàn màn hình); bí cảnh là sự kiện thế giới riêng kiểu cổng (ngẫu nhiên, tồn tại 1 tháng, tốn 1 lượt, vào rồi không rút, thường 1-2 vòng / lớn 5-6 vòng, có thể nhiều cổng); đi dở thì lưu DB và tiếp tục đúng chỗ. Xong `game/kich_ban.py` (engine đồ thị nút; `kiem_tra()` thêm luật mỗi nút lua_chon phải có một lựa chọn không điều kiện, tránh kẹt). Xong bước 1: `game/kich_ban_nap.py` nạp `data/chi_so/kich_ban/<ma>.json` (cấu trúc) + `data/noi_dung/kich_ban/<ma>.json` (lời kể: `ten`, `nut.<id>.loi_ke`, thêm `nhan` / `thang`+`thua` / `dung`+`sai` theo loại nút; không chữ số), kiểm tra mã vật phẩm, tệp cấu trúc trống thì bỏ qua, nối vào `kiem_tra_chi_so.py` và lúc khởi động web. Xong bước 2: bảng `KichBanDangChay` (mới, `create_all` tự tạo), `kich_ban_chay.py` với `app.mo_kich_ban(ma)` (mở lượt, trả id) và route JSON `GET /kich-ban/<id>`, `POST /kich-ban/<id>/chon`; mỗi bước áp hiệu ứng và lưu một commit; hiệu ứng `thuong` chỉ cộng vào `ChienDau.duong_thuong` khi kịch bản kết thúc (tháng dưỡng thương); đấu trong kịch bản không kết thù, không rơi đồ. 199 test qua trên máy Claude, chưa chạy trên máy người dùng. Đã tạo 13 cặp tệp rỗng (`khao_hach_noi_mon`, `bi_canh_thuong_luyen_khi_01..08`, `bi_canh_lon_luyen_khi_01..04`) và `PROMPT_5C.md` cho Antigravity. Chờ người dùng dán nội dung rồi chạy `python kiem_tra_chi_so.py`. Xong bước 3: popup toàn màn hình `static/kich_ban.js` (+ CSS `.kb-*` trong `tu_tien.css`): trang có `#kich-ban-cho[data-id]` (do `tu_tien_context` đặt khi còn lượt dở) thì tự mở popup, không đóng được tới khi kịch bản xong, tải lại trang vẫn mở đúng nút; đóng thì nạp lại `#main`. Xong bước 4: `combat.dau_tap` (đấu tập thuần tính toán, không động DB nên thua không hậu quả; kịch bản đang dùng nó); thương tích đã có sẵn (`ChienDau.duong_thuong`, tính bằng tháng), không làm hệ thống mới. 202 test qua trên máy Claude. Chưa làm: khảo hạch Nội môn nối vào game, bí cảnh (bảng cổng, đếm ngược, trừ lượt), Diễn Võ Trường dùng `dau_tap` (5c-2), tên kết quả `ket_thuc` chưa được code ép (khảo hạch: dat_top/dat/truot; bí cảnh: dai_thanh_cong/thanh_cong/hoa/that_bai, theo `PROMPT_5C.md`). Chi tiết ở `KE_HOACH.md` mục 5c. Chương 1 vẫn chạy bằng `game/khao_hach.py` cũ.
0. 5b đã chạy ổn trên máy người dùng. Vừa xong giao diện thế giới mở: mỗi địa điểm là một trang riêng `/ban-do/<tên>` với hiệu ứng mây (`static/may.js`, GSAP), ẩn thanh tab khi ở ngoài; Phường Thị tông môn (Đan Dược, Phù Lục, Thu Mua, lọc phẩm theo chức vị) và Tiên Thành (Công Pháp, Pháp Bảo, Trận Pháp) bán hàng khác nhau. Người dùng đã chạy thử mây (2026-12-12); tiếng gió chưa làm. 5c chỉ làm khi người dùng bảo "bắt đầu làm".
1. Dùng thử trận pháp, đan dược và dưỡng thương mới, chỉnh số liệu trong `data/chi_so/` (`vat_pham.json`, `chien_dau.json`, xem README ở đó), chạy `python kiem_tra_chi_so.py`.
2. Bảng `TranPhap` là bảng mới nên `db.create_all()` tự tạo, không cần xóa bảng cũ.

Lịch Luyện: không hiện tỉ lệ thắng; địch hiện tu vi và hệ, linh căn ẩn; thua thì kết thù (tối đa 3).

- Hiệu ứng quay linh căn kiểu gacha: `static/gacha.js` (sao băng, chớp sáng, sao hiện dần, quay x1 / x10 (100 linh thạch, chọn 1 hoặc bỏ hết), 5 sao lật kèo 60%). Thử: console `GACHA.thu(10)`.

**Hiệu ứng Động Phủ bằng pixelfx (2026-12-14), chờ người dùng xem trên trình duyệt:** `static/dong_phu.js` giữ cảnh núi/nhân vật vẽ bằng code (không dùng `dong_phu_nen.webp`, `nhan_vat.png`), hiệu ứng lấy từ thư viện pixelfx (MIT) chép vào `static/pixelfx/` (**bỏ qua `core/` và `fx/arcane/` khi đọc**); hiệu ứng tự viết ở `static/pixelfx/fx/dong_phu/hieu-ung.js`. Đột phá trượt chưa có hiệu ứng riêng.

**Kho Đồ dùng pixelfx như Động Phủ (2026-12-14), chờ xem trên trình duyệt:** `static/kho_do.js` nạp vòng rune, trận ngoài, linh khí giống Động Phủ; món lơ lửng có hào quang, hạt quay, vòng nở khi đeo (`static/pixelfx/fx/kho_do/hieu-ung.js`: `haoQuang`, `bayToi`), bóng trên bệ đá, kiếm vẽ lại có sáng/tối. Kiếm đã vẽ lại bằng pixelfx (`static/pixelfx/fx/kho_do/kiem.js`: kiếm tu tiên mảnh, nghiêng, lưỡi khí, vòng rune, tua vàng; nguồn nháp ở repo pixelfx `src/fx/kho-do/`). Ngọc (`ngoc.js`, dùng cho châu, tâm, hoàn, luân, bội) và phù (`phu.js`) cũng vẽ lại bằng pixelfx. Ấn, kính, phiến, đăng vẫn là hình vẽ tay có hào quang.
