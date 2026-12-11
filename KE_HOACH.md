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
- [ ] Sự kiện: chỉ dùng dữ liệu viết sẵn, hay hybrid có API? (khuyên: bắt đầu bằng dữ liệu sẵn)
- [x] Tên database / user / cổng MariaDB: `tuhoc` / `root` / 3306 (mật khẩu để trong file `.env`, không ghi ở đây)

## 3. Cấu trúc thư mục

```
app.py, config.py, models.py
game/           cultivation, linh_can, cong_phap, chi_so, su_kien, cau_hinh  (logic thuần Python)
                combat.py sẽ thêm ở giai đoạn 4
data/chi_so/    mọi con số chỉnh được (+ README.md giải thích từng số)
data/noi_dung/  cong_phap/*.json, su_kien/*.json (chỉ là chữ)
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
- **Hợp linh căn** → hệ số linh lực được cộng thêm. **Không hợp** → bị trừ hoặc không học được.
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
- [ ] Hấp thụ linh lực có phản hồi tức thì (hiệu ứng linh lực, thanh tu vi chạy)
- [ ] Đột phá là khoảnh khắc đặc biệt (sự kiện, có tỉ lệ thành công)
- [ ] Có phần thưởng bất ngờ (cơ duyên xác suất thấp)
- [ ] Thua trận không mất vĩnh viễn (chỉ mất ít linh lực hoặc phải dưỡng thương)

---

## 5. Các giai đoạn

Mỗi giai đoạn có tiêu chí kiểm tra. Chỉ sang giai đoạn sau khi giai đoạn trước dùng được.

### Giai đoạn 0: Chuẩn bị
- [ ] Cài Python, tạo môi trường ảo (venv)
- [ ] Tạo database trong MariaDB và user riêng cho dự án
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
- [ ] (Tùy chọn) Thêm API sinh lời kể; code vẫn quyết định kết quả số liệu
- **Kiểm tra:** mỗi lần đột phá hoặc xong nhiệm vụ ngày xuất hiện một sự kiện phù hợp

### Giai đoạn 4: Chiến đấu và trang bị
- [ ] Bảng vật phẩm, kho đồ, trang bị
- [ ] Tính lực chiến (tu vi + trang bị + công pháp + khắc hệ)
- [ ] Kẻ thù và công thức thắng / thua
- [ ] Phần thưởng / hậu quả sau trận
- [ ] Unit test cho `combat.py`
- **Kiểm tra:** chênh lệch lực chiến lớn thì kết quả chắc chắn; chênh nhỏ thì ngẫu nhiên theo xác suất

### Giai đoạn 5: Thế giới
- [ ] Tông môn của nhân vật (chức vị, nhiệm vụ tông môn)
- [ ] Các tông môn khác
- [ ] NPC, kẻ thù có tên
- [x] Cơ duyên (làm sớm ở giai đoạn 3)
- [ ] Trận pháp, phù lục hoạt động đầy đủ
- **Kiểm tra:** gặp lại cùng một NPC qua nhiều sự kiện, quan hệ được ghi nhớ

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

## 7. Tiến độ hiện tại

- **Đang ở:** Giai đoạn 3. Code và nội dung đã xong, 71 test qua.
- **Việc kế tiếp:** chạy thử trên máy, chỉnh số liệu trong `data/chi_so/`, rồi sang giai đoạn 4 (chiến đấu).

---

## 8. Ý tưởng để dành (chưa làm)

- (ghi vào đây những ý tưởng mới nảy ra, để không làm lệch giai đoạn đang làm)
