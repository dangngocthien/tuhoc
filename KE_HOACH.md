# KẾ HOẠCH DỰ ÁN: WEB TỰ HỌC TU TIÊN

> File này là bản đồ của dự án (bản viết lại ngày 2026-12-12, thay bản cũ).
> Mỗi khi làm xong một việc, đổi `[ ]` thành `[x]`. Cập nhật mục **Tiến độ hiện tại** sau mỗi lần làm việc.
> Trạng thái thật của code nằm ở `TINH_TRANG.md` (đọc file đó trước). File này là lộ trình.

**Cách đọc các nhãn trong file:**

- **[Đã chốt]**: người dùng đã xác nhận, không hỏi lại.
- **[Đề xuất]**: Claude đề xuất, người dùng chưa phản đối nhưng chưa xác nhận rõ. Chỉnh khi làm.
- **[Còn mở]**: chưa quyết, cần hỏi người dùng trước khi làm.

---

## 1. Mục tiêu

Một web **chạy local, dùng một mình**, vừa là danh sách việc cần làm (kiểu Google Tasks), vừa là game tu tiên dạng chữ. Làm việc học thật → nhận linh lực → tăng tu vi → mạnh lên trong thế giới tu tiên.

**Nguyên tắc dự án:** nhẹ, dễ mở rộng, làm cốt lõi trước, ảnh để sau cùng. Game không phụ thuộc API (Gemini): hết token hoặc không gọi được thì mọi chức năng vẫn dùng bình thường; tránh gọi API cho việc không cần thiết.

## 2. Nguyên tắc làm việc (Claude và người dùng)

- **Chỉ viết code khi người dùng nói "bắt đầu làm"** (hoặc yêu cầu rõ ràng). Trước đó chỉ bàn, đề xuất, vẽ sơ đồ.
- **Không viết nội dung JSON.** Khi code, chỉ tạo **file JSON rỗng** (hoặc chỉ có khung), rồi đưa **prompt cho ChatGPT** viết nội dung; người dùng tự dán vào. Sau khi dán thì chạy script kiểm tra.
- Viết code đúng phần cần, không viết lại cả project, tiết kiệm token.
- Làm theo **lát cắt dọc** nhỏ, mỗi lát dùng được độc lập rồi mới sang lát sau.
- Mọi con số chỉnh được nằm ở `data/chi_so/`, chữ nằm ở `data/noi_dung/` (xem `TINH_TRANG.md`, mục Quy ước khi sửa code).

## 3. Công nghệ

| Phần          | Lựa chọn                                                                | Ghi chú                                                                                      |
| ------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Server        | Python + Flask                                                          |                                                                                              |
| Giao diện     | Jinja2 + HTMX, SVG/CSS cho bản đồ, GSAP, Howler (đã có trong `static/`) | Không cần build, không dùng ảnh                                                              |
| Database      | MariaDB, SQLAlchemy                                                     | Chưa có migration: bảng mới thì `create_all()` tự tạo, đổi cột bảng cũ thì phải `DROP TABLE` |
| Nội dung game | File JSON trong `data/`                                                 | Thêm nội dung không cần sửa code                                                             |
| API           | Gemini (`gemini-3.5-flash-lite`)                                        | Chỉ viết lời kể, sau khi code đã tính xong kết quả. Hạn mức 15 RPM / 250K TPM / 500 RPD      |

## 4. Cấu trúc thư mục

```
app.py, config.py, models.py
game/           cultivation, linh_can, cong_phap, chi_so, su_kien, combat, vat_pham, cau_hinh, loi_ke_api   (hiện có)
                tong_mon, khao_hach, the_gioi, npc                                                         (Phần 2, đề xuất)
data/noi_dung/  cong_phap, su_kien, chien_dau, vat_pham                                                    (hiện có)
                the_gioi (địa điểm, cốt truyện), khao_hach, npc, tong_mon                                  (Phần 2, đề xuất)
data/chi_so/    mọi con số chỉnh được (+ README.md)  ->  thêm tong_mon.json, khao_hach.json, the_gioi.json (đề xuất)
templates/, static/, tests/
kiem_tra_chi_so.py, kiem_tra_cong_phap.py, kiem_tra_su_kien.py   (+ script kiểm tra cho nội dung Phần 2)
```

---

## 5. Hệ thống hiện có (đã xong, giai đoạn 1 đến 4)

Tóm tắt, chi tiết số liệu xem `TINH_TRANG.md` và `data/chi_so/README.md`.

### 5.1 Trang học và trang tu tiên

- **Trang học** `/`: danh sách việc, không có gì về game. Nút lá trúc ở góc phải để sang trang tu tiên.
- **Trang tu tiên** `/tu-tien`: giao diện riêng, không hiện tên việc.
- Cầu nối duy nhất: việc xong thành linh lực chờ hấp thụ (độ khó × 10). Trang học không bao giờ ghi vào dữ liệu nhân vật.

### 5.2 Tu luyện

- 9 cảnh giới × 9 tầng (81 level). Linh lực = độ khó × 10 × hệ số linh căn × hệ số công pháp.
- Thời gian tu luyện không theo đồng hồ thật: 1 điểm độ khó = 1 tháng tu luyện. Linh thạch = tổng điểm độ khó.
- Qua cảnh giới mới phải bấm Đột phá, tỉ lệ thành công giảm dần, có bảo hiểm +5% mỗi lần trượt.
- Linh căn: Ngũ hành và biến dị (gacha). Công pháp 4 phẩm (Phàm, Hoàng, Huyền, Địa), 21 mỗi phẩm. Khắc chế: khắc ×1.2, bị khắc ×0.8.

### 5.3 Chiến đấu và đồ

- Lịch Luyện: lượt khiêu chiến, đánh theo lượt, kẻ thù cũ (tối đa 3), dưỡng thương theo chênh lệch tầng.
- Pháp bảo (đeo tối đa 2), phù lục (mang 1), trận pháp Tụ Linh (đặt ở Động Phủ), đan dược hồi phục (giảm tháng dưỡng thương), Kho Đồ.

### 5.4 Sự kiện (đã chỉnh ở 5a)

- Cứ 5 tháng tu luyện một sự kiện: thường 70%, cơ duyên 30% (chỉ Tiểu 69 và Trung 31; Đại và Thiên tỉ lệ rơi 0, chờ làm sự kiện thế giới).
- Nội dung đã viết: thường 10, Tiểu 8, Trung 6, Đại 5, Thiên 4, đột phá 8.
- API Gemini viết lời kể cho đột phá và cơ duyên Đại, Thiên.

### 5.5 Giữ hứng thú (kiểm tra lại khi thiết kế mỗi giai đoạn)

- [x] Hấp thụ linh lực có phản hồi tức thì (hiệu ứng, thanh tu vi chạy)
- [x] Đột phá là khoảnh khắc đặc biệt (sự kiện, có tỉ lệ thành công)
- [x] Có phần thưởng bất ngờ (cơ duyên xác suất thấp)
- [x] Thua trận không mất vĩnh viễn (chỉ dưỡng thương, kết thù)

---

## 6. Phần 2: Thế giới mở (thiết kế chi tiết)

### 6.1 Ba tầng giao diện [Đã chốt]

| Tầng                      | Nội dung                                                                                              | Ghi chú                                                        |
| ------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Trang học `/`             | Việc cần làm                                                                                          | Như cũ                                                         |
| Trang tu tiên (UI cũ)     | Phần **của bản thân, không di chuyển**: Động Phủ, Đạo Thân, Linh Căn, Công Pháp, Kho Đồ               | Giữ nguyên giao diện hiện tại                                  |
| **Bản đồ thế giới** (mới) | Mọi thứ phải "đi ra ngoài": tông môn, Phường Thị và Tiên Thành, Lịch Luyện, địa điểm sự kiện thế giới | Giao diện đặc biệt, vì đây là phần cốt truyện, phấn khích nhất |

- Vào bản đồ bằng một nút riêng kiểu nút lá trúc.
- Bản đồ là các địa điểm, mỗi nơi có nút bấm; bấm thì mở khung chi tiết với các nút hành động. Không chuyển trang.
- **Bản đồ mở dần theo chức vị** [Đã chốt]: ban đầu chỉ thấy khu Tạp dịch; thăng chức thì khu mới hiện ra (sương mù tan, có hiệu ứng và âm thanh).
- Phong cách: thủy mặc bằng SVG/CSS, không ảnh. Vị trí các điểm đặt trong `data/chi_so/the_gioi.json`, mô tả địa điểm trong `data/noi_dung/the_gioi/`. Ảnh bản đồ thật để giai đoạn 6.
- **Chuyển ra bản đồ** [Đã chốt]: Phường Thị (tách thành hai, xem 6.7) và Lịch Luyện. Các tab còn lại ở lại UI cũ.
- [Đề xuất] Lịch Luyện mở từ đầu (không khóa sau chức vị) để không mất lối chơi sớm đang có.

### 6.2 Chức vị và mở khóa

Năm bậc: **Tạp dịch → Ngoại môn → Nội môn → Chân truyền → Thánh tử**. Thăng chức không chỉ đổi tên mà **mở khóa quyền hạn** (nguồn: tiểu thuyết tiên hiệp, Gemini tổng hợp, người dùng đưa).

| Chức vị     | Nơi ở (linh khí)                             | Công pháp, vũ khí                                                                                   | Tài nguyên                                         | Đặc quyền                                                         |
| ----------- | -------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ----------------------------------------------------------------- |
| Tạp dịch    | Khu tập thể chân núi (loãng nhất)            | Công pháp dẫn khí đại trà, công cụ lao động                                                         | Vài linh thạch hạ phẩm, cơm thường                 | Vào Vụ Công Đường nhận việc vặt; cấm vào nội môn và Tàng Kinh Các |
| Ngoại môn   | Động phủ đá sườn núi, tụ linh trận cấp thấp  | Tàng Kinh Các tầng 1, Khí Các / Đan Các tầng 1, pháp khí chế thức                                   | Lương tháng cố định + đan dược cơ bản              | Ra ngoài làm nhiệm vụ treo thưởng; nghe giảng đạo mỗi tháng       |
| Nội môn     | Động phủ độc lập núi chính (gấp 3 đến 5 lần) | Tàng Kinh Các tầng 2 và 3, bí thuật; Linh Thú Viên, Linh Dược Viên                                  | Tăng vọt, đan dược đột phá, **danh ngạch bế quan** | Sai khiến tạp dịch và ngoại môn; bái sư; mua giảm giá             |
| Chân truyền | Ngọn núi phụ riêng / tiểu bí cảnh            | Tàng Kinh Các tầng cao nhất (Trấn Phái Bí Điển), pháp bảo bản mệnh, phù hộ mệnh; sư phụ thân truyền | Cung cấp theo nhu cầu tu luyện                     | Quyền nghị sự; lập thế lực riêng; dẫn đội chinh phạt              |
| Thánh tử    | Thánh Tử Điện (linh mạch chính)              | Cấm Địa Tổ Sư, truyền thừa tổ sư, mượn Trấn Tông Chi Bảo                                            | Ngân khố tông môn + khí vận                        | Điều động trưởng lão, ngoại giao, quyền kế vị                     |

**Cách mỗi mục nối vào hệ thống hiện có** [Đề xuất, số cụ thể chỉnh trong `data/chi_so/tong_mon.json`]:

- **Nơi ở** = hệ số linh khí nhân vào linh lực hấp thụ (cùng chỗ với trận pháp Tụ Linh).
- **Tàng Kinh Các theo tầng** = phẩm công pháp mua được: tầng 1 Phàm, tầng 2 và 3 Hoàng và Huyền, tầng cao nhất mở Địa.
- **Lương tháng** từ Ngoại môn: mỗi tháng tu luyện nhận một lượng linh thạch cố định (Tạp dịch nhận rất ít).
- **Giảm giá** từ Nội môn: áp dụng ở phường thị của tông môn (6.7).
- **Danh ngạch bế quan**: nơi tu luyện có hệ số linh lực cao, hạn theo tháng (cùng kiểu trận pháp).
- **Để sau cùng** (chưa vào lát nào): Linh Thú Viên, Linh Dược Viên, sai khiến người dưới, lập thế lực, nghị sự, quyền kế vị.

### 6.3 Điểm cống hiến

- **Hai số** [Đề xuất]: **cống hiến tích lũy** (làm ngưỡng thăng chức, không bị trừ) và **cống hiến khả dụng** (tiêu ở Bảo Khố). Tránh tình huống đổi đồ xong thì tụt khỏi điều kiện thăng chức.
- **Nguồn cống hiến khác nhau theo bậc**:

| Bậc         | Nguồn cống hiến                                                              |
| ----------- | ---------------------------------------------------------------------------- |
| Tạp dịch    | Làm việc vặt, trồng trọt, dọn dẹp (Vụ Công Đường)                            |
| Ngoại môn   | Săn yêu thú, hộ tống, khai thác ngoài tông môn (Nhiệm Vụ Đường, treo thưởng) |
| Nội môn     | Lập chiến công, phá cứ điểm địch, tìm tài nguyên lớn                         |
| Chân truyền | Công huân cứu tông môn, mang về bảo vật trấn phái                            |

- **Không lấy trực tiếp từ việc học** [Đề xuất]: để trang học vẫn không dính gì đến game. Việc học chỉ tạo linh lực và tháng tu luyện.
- **Cần cơ chế "tốn gì để làm nhiệm vụ"** [Đề xuất]: mỗi tháng tu luyện hấp thụ được cấp lượt hành động tông môn, nên việc học vẫn là động lực duy nhất. **Kiểm tra cơ chế lượt Lịch Luyện hiện có (`ChienDau.luot`, `thang_du`) trước khi quyết dùng chung hay thêm riêng.**
- Nhiệm Vụ Đường: nhiệm vụ ghép ngẫu nhiên từ mẫu (đi đâu, làm gì, thưởng gì), lọc theo chức vị. Lịch Luyện là một loại nhiệm vụ trong đây.

### 6.4 Khảo hạch thăng chức

**Là một sự kiện đặc biệt của thế giới mở** [Đã chốt], không thuộc sự kiện hằng ngày ở Động Phủ.

**Điều kiện và lịch:**

- Khi đủ **cảnh giới + cống hiến tích lũy** thì đủ điều kiện dự thi.
- **Tổ chức cố định theo thời gian** [Đã chốt]: theo tháng tu luyện. Thất bại thì **phải chờ đúng kỳ tổ chức sau** mới đăng ký thi lại. Thất bại không mất gì khác.
- [Đã chốt] Chu kỳ mỗi chương (tháng tu luyện): Ngoại môn 12, Nội môn 36, Chân truyền 60, Thánh tử 120. Số của chương 1 nằm ở `data/chi_so/tong_mon.json`.
- [Đề xuất] Tới kỳ mà chưa đủ điều kiện thì bỏ qua kỳ đó. Tháng tu luyện nhảy vọt qua nhiều kỳ thì chỉ xử lý **kỳ gần nhất** (giống quy tắc "chỉ một sự kiện chờ cùng lúc"). Khảo hạch nằm ở **hàng chờ riêng**, tách khỏi sự kiện hằng ngày.

**Bốn khảo hạch** (nguồn: tiểu thuyết, người dùng đưa):

| Chuyển bậc             | Yêu cầu cảnh giới                                 | Hình thức khảo hạch                                   | Nút thắt kịch tính                           |
| ---------------------- | ------------------------------------------------- | ----------------------------------------------------- | -------------------------------------------- |
| Tạp dịch → Ngoại môn   | Luyện Khí sơ / trung kỳ                           | Đo tu vi bia đá, đấu lôi đài cơ bản                   | Quản sự chèn ép, nuốt điểm cống hiến         |
| Ngoại môn → Nội môn    | Luyện Khí đại viên mãn (đỉnh phong cảnh giới đầu) | Đo bia, lôi đài tranh Top (bí cảnh là sự kiện riêng)  | Phe phái ám sát, tranh giành danh ngạch      |
| Nội môn → Chân truyền  | Đột phá đại cảnh giới (Trúc Cơ / Kim Đan)         | Vượt tháp Vấn Tâm + trưởng lão nhận đồ đệ             | Trưởng lão phe địch gài bẫy tăng độ khó      |
| Chân truyền → Thánh tử | Đứng đầu thế hệ trẻ (Kim Đan đỉnh / Nguyên Anh)   | Quyết chiến giữa các Chân truyền + nhận chủ Thánh khí | Nội phản, chính biến ngay trong lễ sắc phong |

**Engine khảo hạch dùng chung**: chương 1 chạy bằng danh sách bước tuyến tính (`game/khao_hach.py`). Từ chương 2 dùng **engine kịch bản** (`game/kich_ban.py`, đồ thị nút rẽ nhánh, xem 5c); bảng dưới là các loại bước ban đầu. Code viết engine một lần, nội dung do ChatGPT viết.

| Loại bước                                     | Dùng ở         | Tái dùng                       |
| --------------------------------------------- | -------------- | ------------------------------ |
| Đo bia đá (kiểm tra ngưỡng tu vi)             | Chương 1       | Công thức tu vi                |
| Lôi đài (một hay nhiều trận)                  | Chương 1, 2, 4 | `combat.py`                    |
| Bí cảnh (kịch bản nhiều vòng, xem 5c)         | Sự kiện riêng  | Engine kịch bản `kich_ban.py`  |
| Tháp Vấn Tâm (chuỗi lựa chọn)                 | Chương 3       | Cách làm lựa chọn của cơ duyên |
| Quyết chiến, nhận chủ Thánh khí, lễ sắc phong | Chương 4       | `combat.py`, bước kể chuyện    |

Mỗi chương chỉ thêm 1 đến 2 loại bước mới, nên làm tăng dần.

**Nút thắt kịch tính = bước rẽ nhánh** [Đề xuất]: mỗi khảo hạch có **một biến cố cố định** (theo bảng trên), nhưng **cách xử lý do người chơi chọn** (2 đến 3 hướng). Kết quả: thành công, thành công nhưng trả giá, hoặc thất bại (chờ kỳ sau). Code quyết định số liệu. Các phản diện (quản sự, phe phái, trưởng lão phe địch) có thể trở thành **kẻ thù cũ** tái xuất ở Lịch Luyện.

### 6.5 Sự kiện: hằng ngày và thế giới

**Sự kiện hằng ngày** (ở Động Phủ):

- [Đã chốt] **Cứ 5 tháng tu luyện một sự kiện** (đổi từ 10). Giữ nguyên mức thưởng và phạt (không giảm).
- [Đã chốt] Chỉ còn 3 loại: **thường, Tiểu, Trung**. Đại và Thiên chuyển sang sự kiện thế giới.
- Tỉ lệ thường 70% / cơ duyên 30% giữ nguyên. Tỉ lệ Tiểu / Trung tính lại cho cân bằng (khoảng 69 / 31, theo 60 : 27 cũ). Tỉ lệ "lấy được" giữ: Tiểu 85, Trung 70.
- Chỉ một sự kiện chờ cùng lúc, chưa chọn thì vẫn nằm đó. Lựa chọn Xông vào / Cẩn thận / Rời đi giữ nguyên.
- Bỏ luật "hết Đại hoặc Thiên thì rơi xuống cấp dưới".
- **Đột phá (`dot_pha.json`) giữ nguyên**, không thuộc chu kỳ 5 tháng.

**Sự kiện thế giới** [Đã chốt: kích hoạt theo vài mốc cố định]:

- Kích hoạt khi: **đạt tu vi (level) nào đó**, **đánh bại bao nhiêu người**, **đánh bại một người cụ thể**, hoặc **gặp một nhân vật cốt lõi**.
- Hai loại:

| Loại                    | Nội dung                                                                                                                                                                                                    | Kích hoạt                                                     |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| **Địa điểm**            | Dùng lại 5 mục Đại + 4 mục Thiên đã viết (Di Tích Kiếm Tiên, Huyền Thiên Bí Cảnh, Vạn Niên Dược Viên, Thái Cổ Long Mộ, Cửu U Luân Hồi Hải, Thiên Đạo Thần Điện...). Lời kể chung chung nên dùng lại nguyên. | Mốc tu vi (và chức vị). Địa điểm **hiện lên bản đồ**.         |
| **Cốt truyện nhân vật** | Nội dung **mới** (lời kể Đại/Thiên không nhắc nhân vật nào)                                                                                                                                                 | Đánh bại người cụ thể, đánh bại N người, gặp nhân vật cốt lõi |

- Địa điểm: **lấy được thì biến mất, trượt thì vẫn nằm trên bản đồ** để thử lại khi mạnh hơn. Tỉ lệ lấy được giữ như cũ (Đại 45%, Thiên 25%; Cẩn thận dễ hơn 15%, nửa thưởng).
- **Hoành tráng**: sự kiện xịn nhận **pháp bảo** (hạng Địa), nên phải có hiệu ứng, âm thanh và khung riêng.
- API Gemini vẫn viết lời kể kết quả cho Đại/Thiên như hiện nay (lỗi thì dùng lời viết sẵn).
- Số liệu mốc kích hoạt nằm trong `data/chi_so/the_gioi.json`.
- **Cần ghi lại "đã thắng ai"** (danh sách mã địch đã đánh bại, đếm số lần thắng). Kiểm tra dữ liệu hiện có (`ChienDau.so_tran`, `KeThu`) có đủ chưa trước khi làm.
- `da_lay` (mã Đại/Thiên đã lấy) chuyển từ `TienTrinhSuKien` sang bảng tiến trình thế giới [Đã chốt].

### 6.6 NPC cốt lõi

- [Đề xuất] **12 nhân vật cốt lõi = 4 chương × 3 vai**: một **phản diện** (nút thắt), một **đồng minh**, một **người dẫn đường**. Mỗi nhân vật có lý do tồn tại rõ ràng. Hạng của "đối thủ tranh Top" lấy từ nhóm này.
- Mỗi người có **thẻ nhân vật**: tên, tính cách, cách xưng hô, câu cửa miệng, điều không nói; và **lời thoại dự phòng viết sẵn** theo mốc (gặp lần đầu, sau khi thăng chức).
- [Đã chốt] 12 NPC cốt lõi **không có độ thân thiết**; chỉ nhân vật nữ ở mục 15 có hảo cảm. Chọn bằng **nút**, không gõ tự do.
- Người thường chỉ có chức danh, không lưu trạng thái, **không dùng API**.
- [Đề xuất] NPC **không chết hay rời tông**: chỉ "đi lịch luyện xa", vắng một thời gian (tránh phải viết thêm nội dung xử lý).
- **API (Gemini) chỉ viết lời thoại nhân vật cốt lõi ở mốc quan trọng** (gặp lần đầu, sau đột phá, Đại Bỉ) và đoạn nối chuyện nhiều hồi; code quyết định kết quả. Cần bảng lưu vài câu gần nhất và trần số lượt gọi mỗi ngày. **Làm bản không API trước**, ổn rồi mới cắm API.
- Không hết nội dung: nhiệm vụ ghép ngẫu nhiên, NPC cũng tu luyện, chuyện nhiều hồi, sự kiện theo chu kỳ.

### 6.7 Phường Thị

Tách thành **hai nơi trên bản đồ** [Đã chốt: điều chỉnh theo mô hình Gemini tổng hợp]:

| Nơi                         | Mô tả                                                                                                                                                                     | Hàng hóa                                          |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| **Phường thị của tông môn** | Khu thương mại dưới chân núi, do tông môn lập. Cửa tiệm kiểu Vạn Bảo Lâu, Bách Thảo Đường: **thu mua lại đồ** từ đệ tử. Gắn với chức vị: **giảm giá cho Nội môn trở lên** | Theo chức vị                                      |
| **Tiên Thành trung lập**    | Thành phố lớn không thuộc môn phái nào, ai vào cũng được, không giảm giá                                                                                                  | Công pháp cơ bản, pháp khí phổ thông, nguyên liệu |

- [Đã chốt] Tiên Thành: khoảng 70% hàng nâng cấp (Hoàng, Huyền) và 30% độc quyền. Làm dần: 5b giữ hàng như Phường Thị cũ; sau đó thêm Chợ Trời (hàng đổi ngẫu nhiên), rồi Đấu Giá, cuối cùng Tình Báo (khi đã có NPC). Đấu giá cũng không bán Địa phẩm.
- **Địa phẩm không bán** (giữ quyết định cũ).

### 6.8 Địa phẩm: bỏ khỏi Lịch Luyện

- [Đã chốt] **Bỏ đồ Địa phẩm ra khỏi rơi ở Lịch Luyện** (pháp bảo, phù, trận pháp, đan dược Địa). Code: đặt tỉ lệ rơi Địa về 0 trong `data/chi_so/vat_pham.json` và sửa kiểm tra ở `game/cau_hinh.py` cho phép; kiểm tra "đan Địa phẩm phải ≥ dưỡng thương tối đa" giữ nguyên.
- [Đề xuất] Địa phẩm đến từ: **sự kiện thế giới Đại và Thiên** (thưởng pháp bảo), **thưởng khảo hạch Chân truyền** (pháp bảo bản mệnh, phù hộ mệnh), **Bảo Khố** (từ bậc Chân truyền, phù, trận pháp, đan dược), **Thánh tử** mượn Trấn Tông Chi Bảo (không giữ).
- [Đề xuất] Đồ Địa đã rơi sẵn trong Kho Đồ của người dùng **giữ nguyên**.

### 6.9 Nhiệm Vụ Đường, Bảo Khố, Diễn Võ Trường

- **Nhiệm Vụ Đường**: xem 6.3.
- **Bảo Khố**: đổi **cống hiến khả dụng** lấy đồ, mở từ Nội môn. Nguồn thứ hai của đồ cao cấp, cần cân với linh thạch (số liệu trong `data/chi_so/`).
- **Diễn Võ Trường**: đấu tập với đồng môn. **Thua không hậu quả, không kết thù, không rơi đồ** (giữ quyết định không lấy đồ đồng môn). Thưởng là cống hiến và danh tiếng. Cần thêm **chế độ đấu tập** và **đánh nhiều trận liên tiếp** vào `combat.py`.

### 6.10 Tông Môn Đại Bỉ và bên ngoài

- **Đại Bỉ mỗi 60 tháng**: 3 vòng, bảng xếp hạng với NPC. **NPC cũng tu luyện**: mỗi tháng tu luyện của người chơi thì NPC tăng một lượng ngẫu nhiên theo tư chất. Hạng cao thưởng lớn, hạng thấp không phạt nặng (thua không mất vĩnh viễn).
- **Bên ngoài** (làm sau cùng): các tông môn khác, thánh tử các tông, đại hội tông môn (nhiều vòng, nhiều lựa chọn, bảng xếp hạng local), trận pháp và phù lục hoạt động đầy đủ.
- Game còn tới Độ Kiếp trong khi Thánh tử chỉ tới Nguyên Anh: Đại Bỉ và phần bên ngoài là nội dung cuối game.

### 6.11 Database (bảng mới, đề xuất, tên cột là bản nháp)

Bảng mới nên không phải `DROP` bảng cũ. Các bảng hiện có giữ nguyên, chỉ chuyển `da_lay`.

```mermaid
erDiagram
  HOSO ||--|| TONG_MON_TIEN_TRINH : "thuộc"
  TONG_MON_TIEN_TRINH ||--o| KHAO_HAO : "đang thi"
  TONG_MON_TIEN_TRINH ||--o{ NPC : "quan hệ"
  HOSO ||--|| TIEN_TRINH_THE_GIOI : "có"
  TONG_MON_TIEN_TRINH {
    int id PK
    string chuc_vi
    int cong_hien_tich_luy
    int cong_hien_kha_dung
    int luot_tong_mon
  }
  KHAO_HAO {
    int id PK
    string chuc_vi_dich
    string buoc_hien_tai
    json lua_chon
    int thang_ky_sau
  }
  NPC {
    string ma PK
    int than_thiet
  }
  TIEN_TRINH_THE_GIOI {
    int id PK
    json da_lay
    json dia_diem_mo
    json da_thang
    int so_lan_thang
  }
```

Chức vị, khảo hạch đang dở, độ thân thiết, địa điểm đã mở, địch đã thắng: tất cả nằm ở bảng riêng, **không đụng `Character` và `HoSo`** (tránh phải `DROP`).

---

## 7. Các giai đoạn

Mỗi giai đoạn có tiêu chí kiểm tra. Chỉ sang giai đoạn sau khi giai đoạn trước dùng được. **Chỉ code khi người dùng bảo "bắt đầu làm".**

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

### Giai đoạn 2: Linh căn, công pháp, cửa hàng

- [x] Chọn / ngẫu nhiên linh căn khi tạo nhân vật (gacha, không bảo hiểm)
- [x] File linh căn (`data/chi_so/linh_can.json`)
- [x] Nội dung công pháp trong `data/noi_dung/cong_phap/` (đủ 4 phẩm, 21 mỗi phẩm)
- [x] Cửa hàng mua công pháp, công pháp đang tu luyện ảnh hưởng hệ số linh lực
- [x] Hợp / không hợp linh căn ảnh hưởng đúng thiết kế

### Giai đoạn 3: Sự kiện

- [x] Định dạng sự kiện trong `data/noi_dung/su_kien/*.json` (chỉ lời kể; tỉ lệ và thưởng ở `data/chi_so/su_kien.json`)
- [x] Đột phá đại cảnh giới có thể thất bại, có bảo hiểm
- [x] Sự kiện định kỳ (đã đổi 10 → 5 tháng ở 5a)
- [x] Nội dung: 10 thường, 8 Tiểu, 6 Trung, 5 Đại, 4 Thiên, 8 đột phá
- [x] API sinh lời kể kết quả (`game/loi_ke_api.py`)

### Giai đoạn 4: Chiến đấu và trang bị

- [x] 4a: lượt khiêu chiến, kẻ thù, đánh theo lượt, khắc hệ, thưởng sau trận, test `combat.py`
- [x] 4b: pháp bảo và phù lục (mua, trang bị), Kho Đồ, rơi đồ
- [x] 4c: trận pháp (Tụ Linh) và đan dược hồi phục
- [x] 4c: dưỡng thương theo chênh lệch tầng; xáo thứ tự địch ở Lịch Luyện
- Đã quyết định không làm: phù tăng tỉ lệ đột phá
- > `pytest` 136 test qua trên máy Claude, **chưa chạy trên máy người dùng** cho phần 4c.

### Giai đoạn 5a: Điều chỉnh nền tảng (nhỏ, làm trước)

- [x] Sự kiện hằng ngày: chu kỳ 5 tháng; bỏ Đại và Thiên khỏi bốc thăm (tỉ lệ rơi 0, giữ khóa trong `su_kien.json` để không đổi cấu trúc); Tiểu 69 / Trung 31; bỏ luật rơi xuống cấp dưới; test mới
- [x] Giữ `dai.json`, `thien.json` (không xóa); chuyển thư mục / đánh dấu sự kiện thế giới khi làm 5b
- [x] Bỏ Địa phẩm khỏi rơi ở Lịch Luyện: thêm `pham_roi_toi_da` = Huyền trong `vat_pham.json`, kiểm tra ở `cau_hinh.py`, `vat_pham.roi()` kẹp theo đó, test mới; đổi chữ ở tab Phường Thị
- [x] Cập nhật `TINH_TRANG.md` và `data/chi_so/README.md`
- Ghi chú: người dùng chưa chạy lại trên máy mình; `pytest` 140 test qua trên máy Claude
- **Kiểm tra:** `pytest` và `python kiem_tra_chi_so.py` qua; không còn sự kiện Đại / Thiên ở Động Phủ; Lịch Luyện không rơi Địa phẩm

### Giai đoạn 5b: Lát cắt dọc chương 1 (Tạp dịch → Ngoại môn)

Mục đích: dựng khung và **kiểm chứng engine** bằng chương đơn giản nhất.

- [x] Bảng mới (6.11) và `game/tong_mon.py`: chức vị, cống hiến (hai số), lượt hành động
- [x] **Bản đồ thế giới**: khung SVG/CSS, nút vào kiểu lá trúc, địa điểm mở dần theo chức vị, khung chi tiết với nút hành động
- [x] Chuyển **Phường Thị** và **Lịch Luyện** ra bản đồ; tách Phường Thị thành phường thị tông môn và Tiên Thành
- [x] Vụ Công Đường (việc vặt cho cống hiến)
- [x] Động Phủ theo bậc (hệ số linh khí), lương tháng
- [x] **Engine khảo hạch** (dữ liệu JSON gồm các bước) + lịch kỳ cố định; loại bước: đo bia, lôi đài
- [x] Biến cố chương 1: quản sự chèn ép (bước rẽ nhánh)
- [x] 3 NPC chương 1 (phản diện, đồng minh, người dẫn đường), **không API**
- **Kiểm tra:** đủ điều kiện, tới kỳ thì khảo hạch nổ ra; đậu thì lên Ngoại môn, bản đồ mở thêm; thất bại thì chờ kỳ sau

### Giai đoạn 5c: Chương 2 (Ngoại môn → Nội môn)

**Quyết định đã chốt:**
- **Khảo hạch** (bắt buộc, theo kỳ): đủ điều kiện, tới kỳ thì popup toàn màn hình nổ ra.
- **Bí cảnh** là sự kiện thế giới mở RIÊNG, không phải một bước của khảo hạch. Giống "gate": ngẫu nhiên, vài tháng mới có, **tồn tại 1 tháng rồi biến mất**, tùy chọn, vào tốn 1 lượt hành động, **vào rồi không rút lui**. Có thể nhiều cổng cùng lúc nhưng hiếm. Có độ hiếm: **thường** (1 đến 2 vòng) và **lớn** (5 đến 6 vòng, icon và hiệu ứng riêng, cốt truyện rõ). Chia theo cảnh giới.
- **Mọi sự kiện thế giới mở** đều lớn: nhiều vòng, nhiều lựa chọn, nhiều kết quả, có đấu, tài nguyên, có thể thương nặng.
- **Một engine kịch bản chung** (`game/kich_ban.py`) chạy khảo hạch Nội môn trở đi, bí cảnh và các sự kiện thế giới về sau: kịch bản là đồ thị nút trong JSON, thêm nhánh hay vòng chỉ sửa JSON, không sửa code. Chương 1 giữ engine tuyến tính cũ (`game/khao_hach.py`), chuyển sang engine mới sau nếu cần.
- **Đi dở thì lưu DB, vào lại tiếp tục đúng chỗ** (tắt máy, đóng trang không mất, không né được bằng cách tải lại).
- Chia hai lát: **5c-1** (engine + khảo hạch Nội môn + bí cảnh + đấu tập), **5c-2** (phần còn lại).

**5c-1:**
- [x] **Engine kịch bản** `game/kich_ban.py`: nút `lua_chon` / `dau` (nhiều trận liên tiếp) / `kiem_tra` / `ket_thuc`; `den` là id nút hay xác suất; điều kiện theo cờ, level, linh thạch, thương; hiệu ứng `co`, `thuong`, `linh_thach`, `cong_hien`, `tu_vi`, `vat_pham`; trạng thái JSON lưu được; `kiem_tra()` bắt nút trỏ sai, mồ côi, cụt, vòng lặp tự động (18 test)
- [x] Nạp kịch bản từ `data/chi_so/kich_ban/` (cấu trúc) + `data/noi_dung/kich_ban/` (lời kể theo id nút), kiểm tra lúc nạp, nối vào `kiem_tra_chi_so.py`
- [x] Bảng lưu tiến trình kịch bản đang chạy (kịch bản nào, nút nào, cờ, thương) + route chạy từng bước, áp hiệu ứng và lưu trong cùng một lần commit
- [x] Popup toàn màn hình dùng chung cho khảo hạch và bí cảnh
- [x] Khảo hạch Nội môn (Luyện Khí đại viên mãn, đấu lôi đài tranh Top, phe phái ám sát) viết bằng kịch bản mới
- [x] Bí cảnh: bảng cổng (kịch bản, độ hiếm, tháng xuất hiện, tháng hết hạn), chu kỳ và tỉ lệ hiếm ở `data/chi_so/`, cổng hiện trên bản đồ kèm đếm ngược, trừ 1 lượt hành động khi vào
- [x] Chế độ đấu tập trong `combat.py` (thua không hậu quả, không rơi đồ, không kết thù)
- [x] Hệ thống thương tích (thương nhẹ / nặng) nếu code hiện tại chưa có; kiểm tra khi làm (đã có sẵn: `ChienDau.duong_thuong` tính bằng tháng, không làm thêm)
- [x] Tạo file rỗng cho nội dung, soạn `PROMPT_5C.md` để AI khác viết kịch bản (13 cặp tệp rỗng đã tạo; chờ người dùng dán nội dung)
- **Kiểm tra:** khảo hạch Nội môn chạy được; cổng bí cảnh xuất hiện và hết hạn đúng tháng; đóng trang giữa chừng rồi vào lại vẫn ở đúng nút

**5c-2:**
- [x] Nhiệm Vụ Đường (nhiệm vụ ghép từ mẫu, lọc theo chức vị), Bảo Khố, Tàng Kinh Các tầng 2 và 3
- [x] Diễn Võ Trường (dùng chế độ đấu tập của 5c-1)
- [x] Sự kiện thế giới loại **địa điểm** (Đại): bản đồ hiện địa điểm khi đạt mốc; hiệu ứng riêng
- [x] Ghi lại "đã thắng ai"; chuyển `da_lay`
- **Kiểm tra:** địa điểm Đại xuất hiện, lấy được thì biến mất, trượt thì còn

### Giai đoạn 5d: Chương 3 và 4 (Chân truyền, Thánh tử)

- [x] Loại bước mới: tháp Vấn Tâm, quyết chiến, nhận chủ Thánh khí, lễ sắc phong (chạy bằng engine kịch bản)
- [x] Pháp bảo bản mệnh, phù hộ mệnh, Địa phẩm ở Bảo Khố, mượn Trấn Tông Chi Bảo
- [x] Sự kiện địa điểm cấp Thiên (thưởng pháp bảo Địa)
- **Kiểm tra:** đi hết 4 chương; Địa phẩm chỉ có từ các nguồn đã định

### Giai đoạn 5e: NPC cốt lõi đầy đủ và cốt truyện nhân vật

- [x] 5e-1: thêm 9 NPC chương 2 đến 4 (cùng 3 NPC chương 1 là 12), thẻ nhân vật, lời thoại dự phòng (gặp lần đầu, sau thăng chức). **Không có độ thân thiết** (xem mục 15). Nội dung: `npc.json`, `PROMPT_5E.md`
- [x] 5e-2: sự kiện thế giới loại **cốt truyện** (đánh bại người cụ thể, đánh bại N người, gặp nhân vật cốt lõi): khóa `cot_truyen` trong `the_gioi.json`, kịch bản `cot_truyen_01..06`
- [x] 5e-3: phản diện thành kẻ thù cũ tái xuất sau khảo hạch (khóa `tai_xuat`)
- [x] 5e-4: cắm API cho lời thoại nhân vật cốt lõi (bảng `LoiThoaiNpc`, trần 300 lần gọi mỗi ngày); 3 mốc: gặp lần đầu, sau thăng chức, sau đột phá. Đại Bỉ để sau
- **Kiểm tra:** tắt API thì mọi thứ vẫn chạy bằng lời dự phòng

### Giai đoạn 5f: Tông Môn Đại Bỉ

- [x] 5f-1, 5f-2: NPC tu luyện (tầng tính theo tháng, cố định theo kỳ), bảng 16 người, 3 vòng mỗi 60 tháng, thưởng theo hạng, bảng xếp hạng ở Khảo Hạch Đài. Chỉ đệ tử Ngoại môn trở lên được dự, người khác chỉ xem
- [x] 5f-3: ba mốc `dai_bi_truoc`, `dai_bi_ta_thang`, `dai_bi_ta_thua` cho lời thoại NPC lõi (API, lưu theo kỳ), theo `PROMPT_5F3.md`

### Giai đoạn 5g: Bên ngoài (làm sau cùng)

- [ ] Các tông môn khác, thánh tử các tông, đại hội tông môn, quyền lực (sai khiến, lập thế lực, kế vị)

### Giai đoạn 6: Hoàn thiện

- [ ] Ảnh đại diện nhân vật / NPC, ảnh bản đồ thật
- [ ] Giao diện đẹp hơn
- [ ] Sao lưu database
- [ ] Cân bằng lại số liệu sau khi dùng thật vài tuần

---

## 8. Việc phải sửa ở code hiện có (tóm tắt, làm ở 5a và 5b)

| Phần           | Sửa gì                                                                      | Chỗ                                                                                              |
| -------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Chu kỳ sự kiện | 10 → 5 tháng                                                                | `data/chi_so/su_kien.json`                                                                       |
| Cấp cơ duyên   | Bỏ Đại, Thiên khỏi bốc thăm; Tiểu / Trung chia lại; bỏ "rơi xuống cấp dưới" | `data/chi_so/su_kien.json`, `game/su_kien.py`, kiểm tra "cộng đủ 100" ở `game/cau_hinh.py`, test |
| Địa phẩm rơi   | Tỉ lệ rơi Địa về 0                                                          | `data/chi_so/vat_pham.json`, `game/cau_hinh.py`, `game/vat_pham.py`, test                        |
| `da_lay`       | Chuyển sang bảng tiến trình thế giới                                        | `models.py`, `game/su_kien.py`                                                                   |
| Chiến đấu      | Chế độ đấu tập; nhiều trận liên tiếp                                        | `game/combat.py`, test                                                                           |
| Giao diện      | Tab Phường Thị, Lịch Luyện ra bản đồ; thêm nút vào bản đồ                   | `templates/`, `static/tu_tien.js`                                                                |
| Tài liệu       | Cập nhật quyết định mới                                                     | `TINH_TRANG.md`                                                                                  |

## 9. Nội dung cần ChatGPT viết (Claude tạo file rỗng và soạn prompt khi làm)

- [ ] Khảo hạch 4 chương (bước, lời kể, bước rẽ nhánh, kết quả)
- [ ] Nhiệm vụ Vụ Đường và Nhiệm Vụ Đường (mẫu ghép)
- [ ] 12 thẻ nhân vật + lời thoại dự phòng theo mốc
- [ ] Cốt truyện nhân vật (sự kiện thế giới loại 2)
- [ ] Mô tả địa điểm trên bản đồ
- [ ] Hàng hóa phường thị tông môn và Tiên Thành (nếu khác Phường Thị cũ)
- [ ] Bảo Khố (danh mục đổi đồ), nếu cần nội dung mới
- Mỗi nhóm có script kiểm tra riêng như `kiem_tra_su_kien.py`.

## 10. Rủi ro

- **Nội dung phình nhanh** (NPC, nhiệm vụ, lời thoại, khảo hạch): chia prompt theo từng tệp nhỏ, có script kiểm tra.
- **Thêm nhiều bảng**: giữ dữ liệu Phần 2 ở bảng riêng, không đụng `Character` và `HoSo`.
- **Cân bằng kinh tế**: thêm Bảo Khố, lương, thưởng sự kiện 5 tháng (không giảm) có thể làm lệch giá trị linh thạch và tốc độ tu vi. Mọi số liệu ở `data/chi_so/`, chỉnh sau khi chơi thật.
- **Hàng chờ chồng nhau**: sự kiện hằng ngày, khảo hạch, sự kiện thế giới cùng chờ. Giữ quy tắc mỗi loại một hàng chờ riêng, chỉ một mục mỗi hàng.

## 11. Các câu hỏi còn mở

Đã chốt ngày 2026-12-12:

1. Khảo hạch: 12 / 36 / 60 / 120 tháng.
2. Tiên Thành: xem 6.7.
3. Lương: Tạp dịch 1, Ngoại môn 4 linh thạch mỗi tháng tu luyện; Ngoại môn thêm 1 đan hồi phục Phàm mỗi 12 tháng (không có đan cộng tu vi).
4. Địa điểm hiện theo tu vi: Đại ở Trúc Cơ sơ kỳ, Thiên ở Kim Đan sơ kỳ.
5. Lượt tông môn tách riêng lượt Lịch Luyện.

---

## 12. Nhật ký làm việc

| Ngày       | Đã làm                                                                                                                                                                                                   | Bước kế tiếp                           |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| 2026-12-11 | Giai đoạn 3: sự kiện, cơ duyên, đột phá có xác suất (65 test qua)                                                                                                                                        | Viết nội dung sự kiện, dùng thử        |
| 2026-12-11 | Gom mọi con số vào `data/chi_so/`, chữ vào `data/noi_dung/`, thêm `cau_hinh.py` (71 test qua)                                                                                                            | Dùng thử, chỉnh số liệu                |
| 2026-12-11 | Thiết kế giai đoạn 4                                                                                                                                                                                     | Duyệt rồi mới code                     |
| 2026-12-11 | Giai đoạn 4: Lịch Luyện, pháp bảo, phù lục, Kho Đồ, rơi đồ                                                                                                                                               | Dùng thử                               |
| 2026-12-11 | API Gemini viết lời kể đột phá và cơ duyên Đại/Thiên (113 test qua, mock)                                                                                                                                | Thử với key thật                       |
| 2026-12-12 | Trận pháp, đan dược, dưỡng thương, xáo thứ tự địch (136 test qua)                                                                                                                                        | Dùng thử, chỉnh số liệu                |
| 2026-12-12 | **Thiết kế Phần 2** (không code): ba tầng giao diện, chức vị, khảo hạch kỳ cố định, sự kiện hằng ngày 5 tháng, sự kiện thế giới, bỏ Địa phẩm khỏi Lịch Luyện, Phường Thị hai nơi; viết lại file kế hoạch | Người dùng duyệt, rồi "bắt đầu làm" 5a |
| 2026-12-12 | **Giai đoạn 5a**: sự kiện 5 tháng, bỏ Đại/Thiên khỏi sự kiện hằng ngày, bỏ Địa phẩm khỏi Lịch Luyện (140 test qua) | Người dùng chạy thử; 5b khi bảo "bắt đầu làm" |
| 2026-12-12 | **Giai đoạn 5b**: tông môn, bản đồ, Vụ Công Đường, khảo hạch chương 1, 3 NPC (chờ nội dung), thu mua (151 test qua) | Dán 2 file JSON theo `PROMPT_5B.md`, chơi thử; 5c khi bảo "bắt đầu làm" |
| 2026-12-12 | **5c-1 (đang làm)**: chốt thiết kế bí cảnh kiểu cổng + engine kịch bản chung; xong `game/kich_ban.py` (171 test qua) | Nối DB, popup, nội dung; xem mục 5c |
| 2026-12-13 | **5e-1 đến 5e-3**: NPC chương 2 đến 4 (`npc.json`, bỏ độ thân thiết), cốt truyện nhân vật (3 loại kích hoạt), phản diện thành kẻ thù cũ (249 test qua); tick 5d; bỏ dòng "bỏ đạo lữ", thêm mục 15 | Dán nội dung theo `PROMPT_5E.md`, chơi thử; 5e-4 khi bảo "bắt đầu làm" |

## 13. Tiến độ hiện tại

- **Đang ở:** 5d và 5e-1 đến 5e-3 đã code xong (2026-12-13), chờ người dùng dán nội dung (`PROMPT_5D2.md`, `PROMPT_5E.md`) và chạy thử.
- **Việc kế tiếp:** 5f (1, 2, 3) đã code xong (2026-12-13); chương trình tiếp theo là 5g, chỉ làm khi người dùng bảo.
- Trận pháp, đan dược, dưỡng thương (4c): người dùng báo test ổn.

---

## 14. Ý tưởng để dành (chưa làm)

- (ghi vào đây những ý tưởng mới nảy ra, để không làm lệch giai đoạn đang làm)

---

## 15. Nhân vật nữ duy nhất, cơ chế hảo cảm [Còn mở]

- **Làm cuối cùng của dự án**, sau mọi giai đoạn khác.
- 12 NPC cốt lõi (6.6) **không có** độ thân thiết. Chỉ nhân vật nữ này có cơ chế hảo cảm.
- Có thể là nữ chính tương lai, có thể trở thành đạo lữ (không còn "bỏ đạo lữ").
- [Còn mở] Thuộc chương nào, phe nào, hảo cảm tăng bằng cách nào, có tác dụng số liệu (buff) hay chỉ cốt truyện, có nhiều kết thúc không, có dùng API cho lời thoại không. Hỏi người dùng trước khi làm.
