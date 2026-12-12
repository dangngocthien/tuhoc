# KẾ HOẠCH DỰ ÁN: WEB TỰ HỌC TU TIÊN

> File này là bản đồ của dự án. Mỗi khi làm xong một việc, đổi `[ ]` thành `[x]`.
> Cập nhật mục **Tiến độ hiện tại** ở cuối file sau mỗi lần làm việc.

---

## 1. Mục tiêu

Một web **chạy local, dùng một mình**, vừa là danh sách việc cần làm (kiểu Google Tasks), vừa là game tu tiên dạng chữ. Làm việc học thật → nhận linh lực → tăng tu vi → mạnh lên trong thế giới tu tiên.

**Nguyên tắc:** nhẹ, dễ mở rộng, làm cốt lõi trước, ảnh để sau cùng. Game không phụ thuộc API (Gemini): hết token hoặc không gọi được thì mọi chức năng vẫn dùng bình thường; tránh gọi API cho việc không cần thiết.

## 2. Công nghệ

| Phần | Lựa chọn | Ghi chú |
|---|---|---|
| Server | Python + Flask | Đã từng dùng |
| Giao diện | Jinja2 + HTMX | Không cần build, cập nhật trang không tải lại |
| Database | MariaDB (đã có) | Dùng SQLAlchemy; Alembic nếu cần đổi cấu trúc bảng |
| Nội dung game | File JSON trong `data/` | Thêm công pháp/sự kiện không cần sửa code |

**Quyết định còn mở:** (điền khi chốt)
- [x] Sự kiện: dùng dữ liệu viết sẵn trước; nếu thêm API thì chỉ để viết lời kể
- [x] Tên database / user / cổng MariaDB: `tuhoc` / `root` / 3306 (mật khẩu để trong file `.env`, không ghi ở đây)

## 3. Cấu trúc thư mục

```
app.py, config.py, models.py
game/           cultivation, linh_can, cong_phap, chi_so, su_kien, combat, vat_pham, cau_hinh  (logic thuần Python)
data/noi_dung/  cong_phap, su_kien, chien_dau, vat_pham (*.json)
data/chi_so/    mọi con số chỉnh được (+ README.md giải thích từng số)
templates/, static/, tests/
kiem_tra_chi_so.py, kiem_tra_cong_phap.py, kiem_tra_su_kien.py
```

## 4. Thiết kế hệ thống tu luyện

### 4.1 Linh căn (nhân vật có khi bắt đầu)
- Linh căn gồm **Ngũ hành**: Kim, Mộc, Thủy, Hỏa, Thổ.
- Linh căn **biến dị** (hiếm): Lôi, Băng, Phong, Quang, Ám.
- Nhân vật có 1 linh căn chính (có thể thêm phụ). Số linh căn ít, thuần = hiếm và mạnh hơn; nhiều = tu chậm hơn.

### 4.2 Công pháp
Mỗi công pháp có: `tên`, `phẩm cấp`, `hệ`, `hệ số linh lực`, `yêu cầu cảnh giới`, `giá`.
- **Hợp linh căn** → hệ số linh lực được cộng thêm. **Không hợp** → công pháp không có tác dụng.
- Phẩm cấp (từ thấp đến cao): **Phàm → Hoàng → Huyền → Địa → Thiên**.
- Công pháp tu luyện (tăng linh lực nhận được) và công pháp chiến đấu (tăng lực chiến) là hai loại khác nhau.

### 4.3 Vật phẩm
| Loại | Tác dụng chính |
|---|---|
| Pháp bảo | Tăng lực chiến, có hệ riêng (kiếm lôi, lò lửa...) |
| Phù lục | Dùng một lần: tăng tỉ lệ đột phá, hỗ trợ chiến đấu |
| Trận pháp | Đặt tại động phủ: tăng linh lực nhận được trong một thời gian |
| Đan dược | Hồi phục, tăng tu vi, hỗ trợ đột phá |

Mỗi món cũng có phẩm cấp Phàm → Thiên và có thể có hệ.

### 4.4 Quan hệ tương sinh tương khắc (dùng trong chiến đấu)
- Ngũ hành: Kim khắc Mộc, Mộc khắc Thổ, Thổ khắc Thủy, Thủy khắc Hỏa, Hỏa khắc Kim.
- Khắc chế → lực chiến nhân hệ số (đề xuất ×1.2); bị khắc → ×0.8.
- Hệ biến dị (Lôi, Băng...): **đã chốt** là giúp tăng linh lực nhận được khi hoàn thành việc và tăng sát thương (dmg). Mức tăng cụ thể chỉnh sau; quy tắc khắc riêng của hệ biến dị làm ở giai đoạn 4.

### 4.5 Công thức
Công thức hiện hành nằm trong `TINH_TRANG.md` và `game/*.py`, số liệu ở `data/chi_so/` (linh lực = độ khó × 10 × hệ số linh căn × hệ số công pháp; tu vi cần theo `canh_gioi.json`). Chiến đấu sẽ tính theo lượt ở giai đoạn 4, không dùng một số lực chiến duy nhất.
Không có trần linh lực mỗi ngày: người dùng tự giới hạn bản thân.

### 4.6 Tách trang học và trang chơi
- **Trang học** (`/`): chỉ là danh sách việc cần làm (thêm, sửa, xóa, hoàn thành, độ khó). Không có gì liên quan đến trò chơi. Có một nút hình lá trúc ở góc phải để sang trang tu tiên.
- **Trang tu tiên** (`/tu-tien`): giao diện riêng. Không hiện tên việc. Chỉ hiện linh lực chờ hấp thụ, nhân vật, cảnh giới... và nút "Về trang học".
- Cầu nối duy nhất: việc đã xong ở trang học thành linh lực chờ hấp thụ (độ khó × 10). Bấm "Hấp thụ linh lực" ở trang tu tiên thì cộng vào tu vi. Trang học không bao giờ ghi vào dữ liệu nhân vật.
- Mỗi trang có CSS riêng (`static/hoc.css`, `static/tu_tien.css`).

### 4.7 Giữ hứng thú (kiểm tra lại khi thiết kế mỗi giai đoạn)
- [x] Hấp thụ linh lực có phản hồi tức thì (hiệu ứng linh lực, thanh tu vi chạy)
- [x] Đột phá là khoảnh khắc đặc biệt (sự kiện, có tỉ lệ thành công)
- [x] Có phần thưởng bất ngờ (cơ duyên xác suất thấp)
- [x] Thua trận không mất vĩnh viễn (chỉ mất ít linh lực hoặc phải dưỡng thương)

---

## 5. Các giai đoạn

Mỗi giai đoạn có tiêu chí kiểm tra. Chỉ sang giai đoạn sau khi giai đoạn trước dùng được.

### Giai đoạn 0: Chuẩn bị
> Chưa xác nhận trên máy người dùng. Hiện cấu hình dùng user `root`, chưa tạo user riêng.
- [ ] Cài Python, tạo môi trường ảo (venv)
- [ ] Tạo database trong MariaDB cho dự án
- [ ] Tạo thư mục dự án, cài Flask, SQLAlchemy, driver MariaDB
- **Kiểm tra:** chạy `flask run`, mở trình duyệt thấy trang "Xin chào"

### Giai đoạn 1: Vòng lặp cốt lõi
- [x] Bảng `Task` và các thao tác thêm / sửa / xóa / hoàn thành
- [x] Bảng `Character` (linh lực, tu vi, cảnh giới, tầng)
- [x] Tính linh lực từ việc đã xong, hấp thụ ở trang tu tiên (không có trần)
- [x] File cảnh giới (`data/chi_so/canh_gioi.json`) và công thức đột phá
- [x] Thanh tiến độ tu vi trên giao diện
- [x] Unit test cho công thức tu vi
- [x] Tách trang học và trang tu tiên (2 giao diện, nút lá trúc)
- **Kiểm tra:** hoàn thành việc ở trang học, sang trang tu tiên hấp thụ thì tu vi tăng đúng công thức; đủ tu vi thì lên tầng

### Giai đoạn 2: Linh căn, công pháp, cửa hàng
- [x] Chọn / ngẫu nhiên linh căn khi tạo nhân vật
- [x] File linh căn (`data/chi_so/linh_can.json`)
- [x] Nội dung công pháp trong `data/noi_dung/cong_phap/` (đủ 4 phẩm, 21 mỗi phẩm)
- [x] Cửa hàng mua công pháp (trừ linh thạch hoặc linh lực)
- [x] Công pháp đang tu luyện ảnh hưởng hệ số linh lực
- [x] Hợp / không hợp linh căn ảnh hưởng đúng như thiết kế
- **Kiểm tra:** mua công pháp hợp hệ → linh lực task sau tăng; công pháp không hợp → bị chặn hoặc giảm

### Giai đoạn 3: Sự kiện
- [x] Định dạng sự kiện trong `data/noi_dung/su_kien/*.json` (chỉ lời kể; tỉ lệ và thưởng nằm trong `data/chi_so/su_kien.json`, bỏ điều kiện cảnh giới/linh căn cho đơn giản)
- [x] Đột phá đại cảnh giới có thể thất bại, có bảo hiểm
- [x] Sự kiện định kỳ: cứ 10 tháng tu luyện một sự kiện (thường hoặc cơ duyên 4 cấp)
- [x] Viết đủ nội dung: 10 thường, 8 Tiểu, 6 Trung, 5 Đại, 4 Thiên, 8 đột phá
- [x] API sinh lời kể kết quả cho đột phá và cơ duyên Đại, Thiên (`game/loi_ke_api.py`); code quyết định kết quả trước, lỗi thì dùng lời viết sẵn
- **Kiểm tra:** mỗi lần đột phá đại cảnh giới có lời kể; cứ 10 tháng tu luyện có một sự kiện chờ chọn

### Giai đoạn 4: Chiến đấu và trang bị
- [x] 4a: lượt khiêu chiến, kẻ thù, đánh theo lượt, khắc hệ
- [x] 4a: thưởng sau trận (đã chốt không hiện tỉ lệ thắng)
- [x] 4a: unit test cho `combat.py`
- [x] 4b: pháp bảo và phù lục (mua, trang bị), Kho Đồ, rơi đồ
- [x] 4c: trận pháp (loại Tụ Linh, đặt ở Động Phủ, hạn theo tháng tu luyện) và đan dược hồi phục (giảm tháng dưỡng thương)
- [x] 4c: dưỡng thương theo chênh lệch tầng với địch; xáo thứ tự địch ở Lịch Luyện
- Đã quyết định không làm: phù tăng tỉ lệ đột phá
- **Kiểm tra:** mạnh hơn hẳn thì gần như chắc thắng; chênh nhỏ thì kết quả ngẫu nhiên theo xác suất

### Giai đoạn 6: Hoàn thiện
- [ ] Ảnh đại diện nhân vật / NPC
- [ ] Giao diện đẹp hơn
- [ ] Sao lưu database
- [ ] Cân bằng lại số liệu sau khi dùng thật vài tuần

---

## 6. Nhật ký làm việc

| Ngày | Đã làm | Bước kế tiếp |
|---|---|---|
| 2026-12-11 | Giai đoạn 3: sự kiện, cơ duyên, đột phá có xác suất (65 test qua) | Viết nội dung sự kiện, chạy `kiem_tra_su_kien.py`, dùng thử rồi chỉnh số liệu |
| 2026-12-11 | Gom mọi con số vào `data/chi_so/`, chữ vào `data/noi_dung/`, thêm `cau_hinh.py` kiểm tra (71 test qua) | Dùng thử, chỉnh số liệu, rồi giai đoạn 4 |
| 2026-12-11 | Thiết kế giai đoạn 4, sửa các chỗ lệch trong tài liệu | Duyệt thiết kế rồi mới viết code |
| 2026-12-11 | Giai đoạn 4: Lịch Luyện, pháp bảo, phù lục, Kho Đồ, rơi đồ; chia tab Phường Thị và Kho Đồ | Dùng thử, chạy `pytest`, chỉnh số liệu |
| 2026-12-11 | API Gemini viết lời kể đột phá và cơ duyên Đại/Thiên (113 test qua, mock) | Thử với key thật; đổi phù Né, chí mạng sang cộng thẳng |
| 2026-12-12 | Trận pháp, đan dược, dưỡng thương theo chênh lệch tầng, xáo thứ tự địch (136 test qua) | Dùng thử, chỉnh số liệu |

## 7. Tiến độ hiện tại

- **Đang ở:** Giai đoạn 4 đã xong (kể cả trận pháp và đan dược).
- **Việc kế tiếp:** dùng thử trận pháp, đan dược rồi chỉnh số liệu trong `data/chi_so/`.

---

## 8. Ý tưởng để dành (chưa làm)

- (ghi vào đây những ý tưởng mới nảy ra, để không làm lệch giai đoạn đang làm)

---

## 9. Phần 2: Thế giới mở (CHƯA LÀM)

### 9.1 Tông môn của mình
- Chức vị: Tạp dịch → Ngoại môn → Nội môn → Chân truyền → Thánh tử (cảnh giới + cống hiến + khảo hạch).
- Nhiệm Vụ Đường (chứa Lịch Luyện), Diễn Võ Trường, Bảo Khố.
- Từ 10 nhân vật cốt lõi trở lên (tên, tính cách, thân thiết, nhớ chuyện), mỗi người có thẻ nhân vật (tính cách, cách xưng hô, câu cửa miệng, điều không nói) và lời thoại dự phòng viết sẵn; người thường chỉ ghi chức danh.
- API (Gemini) chỉ viết lời thoại của nhân vật cốt lõi ở mốc quan trọng (gặp lần đầu, thân thiết tăng, sau đột phá, Đại Bỉ) và đoạn nối chuyện nhiều hồi; code quyết định kết quả. Chọn bằng nút, không gõ tự do. Cần bảng lưu vài câu gần nhất và trần số lượt gọi mỗi ngày. NPC thường không dùng API.
- Không hết nội dung: nhiệm vụ ghép ngẫu nhiên, NPC cũng tu luyện, chuyện nhiều hồi, sự kiện theo chu kỳ.
- Tông Môn Đại Bỉ mỗi 60 tháng: 3 vòng, bảng xếp hạng với NPC.

### 9.2 Bên ngoài
- Các tông môn khác, thánh tử các tông.
- Sự kiện cực lớn (đại hội tông môn): nhiều vòng, nhiều lựa chọn, bảng xếp hạng local.
- Trận pháp, phù lục hoạt động đầy đủ.

### 9.3 Hình ảnh
- NPC chính có tên và ảnh riêng; NPC thường chỉ ghi chức danh.
