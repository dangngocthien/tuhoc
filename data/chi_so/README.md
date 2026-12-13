# Chỉ số game: nơi duy nhất để cân bằng

Muốn game nhanh hơn, chậm hơn, dễ hơn, khó hơn thì chỉ sửa các file trong thư mục này.
Nội dung chữ (lời kể, công pháp) nằm ở `data/noi_dung/`, không phải ở đây.

Sửa xong: chạy `python kiem_tra_chi_so.py` (báo lỗi nếu gõ sai), rồi **khởi động lại web** để có hiệu lực.
Nếu file sai thì web không khởi động và báo rõ file nào, chỗ nào.

Quy ước: mọi tỉ lệ ghi theo **%** (30 nghĩa là 30%), trừ hệ số nhân (1.5 nghĩa là ×1.5).

## tu_luyen.json
- `linh_luc_moi_do_kho`: linh lực gốc của một việc = độ khó × số này.
- `he_so_tieu_canh`: trong một cảnh giới, tầng sau cần tu vi gấp ngần này tầng trước.

## canh_gioi.json
Danh sách cảnh giới, từ thấp lên cao (đừng đổi thứ tự).
- `tang`: số tầng. `diem`: số điểm độ khó cần để qua cả cảnh giới (khi tu đúng phẩm công pháp).
- `he_so_chuan`: hệ số công pháp chuẩn của cảnh giới đó. Tu vi cần của cảnh giới = `diem` × 10 × `he_so_chuan`.
- **Chỉnh tốc độ lên cảnh giới chủ yếu ở đây.**

## linh_can.json
- `gia_quay`: linh thạch mỗi lần quay (lần đầu miễn phí).
- `bac`: các bậc linh căn. `ti_le` của các bậc cộng lại phải bằng 100. `he_so` là hệ số linh lực nhận được.
  `so_he` là số hệ của bậc đó, `nhom` là lấy từ ngũ hành hay biến dị.

## chi_so_nhan_vat.json
- `chi_so`: chỉ số gốc (`goc`), nhân mỗi tầng (`nhan_moi_tang`) hoặc cộng mỗi cảnh giới (`cong_moi_canh_gioi`).
- `thien_ve_he`: mỗi hệ linh căn thiên về chỉ số nào. `phan_tram_thien_ve`: mức tăng (%).

## cong_phap.json
Số liệu chuẩn mỗi phẩm công pháp: `canh_gioi` yêu cầu, `gia` (linh thạch),
`tu_luyen` / `chien_dau` / `vo` là hệ số linh lực của công pháp tu luyện, chiến đấu, Vô hệ.
Sau khi đổi, chạy thêm `python kiem_tra_cong_phap.py` để thấy công pháp nào lệch chuẩn.

## su_kien.json
- `thang_moi_su_kien`: cứ ngần này tháng tu luyện có một sự kiện. `co_duyen_phan_tram`: tỉ lệ sự kiện là cơ duyên (còn lại là thường).
- `thuong`: sự kiện thường. `tu_vi_phan_tram`: thưởng tu vi bằng ngần này % tu vi của một tầng. `linh_thach`, `mat_linh_thach`: khoảng [nhỏ, lớn], nhân theo cảnh giới (Luyện Khí ×1, Trúc Cơ ×2...).
- `can_than`: lựa chọn "Cẩn thận": dễ hơn `de_hon_phan_tram`%, chỉ nhận `thuong_phan_tram`% thưởng, tỉ lệ lấy không quá `lay_toi_da_phan_tram`.
- `cap`: bốn cấp cơ duyên **theo thứ tự tieu, trung, dai, thien (đừng đổi)**:
  - `ti_le_roi_phan_tram`: tỉ lệ rơi trong số cơ duyên (bốn cấp cộng lại phải bằng 100). **Đại và Thiên đặt 0**: chúng là sự kiện thế giới (Phần 2), không còn rơi ở sự kiện hằng ngày. Đặt lại số dương thì chúng rơi trở lại.
  - `ti_le_lay_phan_tram`: tỉ lệ lấy được khi "Xông vào".
  - `linh_thach`: khoảng thưởng linh thạch. `tu_vi_phan_tram`: thưởng tu vi so với một tầng.
  - Trượt thì mất: `phat_linh_thach` (khoảng, hoặc `null` là không mất) và `phat_tu_vi_phan_tram` (% tu vi hiện có).
  - `bien_mat`: `true` nghĩa là lấy được rồi thì cơ duyên đó biến mất.

## dot_pha.json
- `ti_le_phan_tram`: tỉ lệ thành công khi đột phá lên Trúc Cơ, Kim Đan, ..., Độ Kiếp (số phần tử = số cảnh giới trừ 1).
- `bao_hiem_phan_tram`: mỗi lần trượt, các lần sau cộng thêm ngần này %, đột phá được thì về 0.
- `mat_khi_truot_phan_tram`: trượt thì mất ngần này % tu vi cần của tầng 9.

## loi_ke_api.json
Nhờ Gemini viết lại lời kể **kết quả** (code đã tính xong thành công/thất bại, thưởng/phạt; API chỉ diễn đạt). Cần `GEMINI_API_KEY` trong `.env`; không có key hoặc API lỗi thì dùng lời kể viết sẵn.
- `bat`: tắt/bật toàn bộ. `model`: tên model. `thoi_gian_cho_giay`: chờ tối đa, quá thì dùng lời viết sẵn.
- `so_tu_toi_da`: lời kể dài hơn thì bỏ. `token_toi_da`: giới hạn đầu ra (chừa dư vì token "suy nghĩ" có thể tính chung).
- `muc_suy_nghi`: `minimal` cho nhanh và rẻ; nếu model báo lỗi 400 vì không nhận thì để `""`.
- `dot_pha`: dùng cho đột phá đại cảnh giới. `co_duyen`: các cấp cơ duyên dùng API (`tieu`, `trung`, `dai`, `thien`; để `[]` là không cấp nào).
- Lời kể có chữ số hoặc ký hiệu định dạng sẽ bị bỏ (tránh con số lệch kết quả thật).
- `loi_thoai`: bật/tắt API viết lời thoại NPC cốt lõi (mốc gặp lần đầu, sau thăng chức, sau đột phá; mỗi mốc gọi một lần rồi lưu). `loi_thoai_tran_ngay`: tối đa bao nhiêu lần gọi mỗi ngày (kể cả lần lỗi); hết thì dùng lời viết sẵn. `loi_thoai_so_cau_nho`: số câu gần nhất của NPC đó đưa vào lời nhắc để khỏi lặp (0 là không đưa).

## chien_dau.json
Lượt đánh, dưỡng thương (`duong_thuong`: thua thì `co_ban` tháng, mỗi tầng địch hơn ta cộng `moi_tang_manh_hon` tháng, mỗi tầng địch yếu hơn trừ `moi_tang_yeu_hon` tháng, kẹp trong `toi_thieu` đến `toi_da`), sát thương, dao động từng trận (`phong_do_phan_tram`), khắc hệ. Sức địch = gốc theo tu vi × `linh_can_dich.he_so` × `phong_do_dich` (× át chủ bài), không quá `suc_manh_toi_da`. Kẻ thù cũ lên 1 tầng mỗi `thang_moi_tang_ke_thu` tháng, tối đa `tang_toi_da`. Thưởng = (2 + `linh_thach_moi_tang` × tầng) × bậc cảnh giới × hệ số linh căn.

## vat_pham.json

Pháp bảo, phù lục, trận pháp, đan dược. Danh sách 4 số xếp theo phẩm Phàm, Hoàng, Huyền, Địa.
`gia` giá mua; `pham_khong_ban` phẩm không bán; `pham_roi_toi_da` phẩm cao nhất rơi được ở Lịch Luyện (hiện Huyền: Địa phẩm không bán và không rơi, chỉ đến từ sự kiện thế giới); `so_o` số ô trang bị (phù chỉ được 1);
`ti_le_roi_phan_tram` tỉ lệ rơi đồ theo hạng địch; `roi_ra_phap_bao_phan_tram`, `roi_ra_dan_phan_tram`, `roi_ra_tran_phap_phan_tram` phần rơi ra là pháp bảo, đan dược, trận pháp (còn lại là phù, tổng không quá 100);
`khac_he_con` phần chỉ số còn lại của pháp bảo khác hệ linh căn; `phu_phan_tram` sức của từng loại phù (`tang` dùng cho mọi phù tăng chỉ số: phù Công, Thủ, Khí huyết, Tốc đánh **nhân** thêm ngần này %; phù Né, Tỉ lệ chí mạng, Sát thương chí mạng **cộng thẳng** ngần này điểm %, ví dụ Né 3% + phù Địa 40 = 43%).

**Trận pháp** (đặt ở Động Phủ, mỗi lần một trận, hết hạn thì mất): `tran_phap.thang` số tháng tu luyện trận có hiệu lực; `tran_phap.phan_tram` linh lực hấp thụ được cộng thêm (khác hệ linh căn còn một nửa, theo `khac_he_con`); `tran_phap.vo_he_so` trận Vô hệ chỉ được ngần này phần sức. Hạn tính theo tháng tu luyện (1 điểm độ khó = 1 tháng), chỉ phần tháng còn trong hạn mới được cộng.

**Đan dược** (chữa thương, dùng một lần): `dan_giam_thang` số tháng dưỡng thương được giảm. Số cuối (Địa) phải ≥ `duong_thuong.toi_da` trong `chien_dau.json` để chữa khỏi hoàn toàn; `kiem_tra_chi_so.py` sẽ báo nếu không.

## tong_mon.json (giai đoạn 5b)

Để trống thì tông môn chưa mở, phần còn lại của game chạy như cũ.

- `thang_moi_luot`, `luot_toi_da`: lượt tông môn (riêng với lượt Lịch Luyện).
- `viec_vat.cong_hien`: [nhỏ, lớn] cống hiến mỗi lượt việc vặt.
- `thu_mua_phan_tram`: giá Phường Thị tông môn mua lại, tính theo giá gốc.
- `bac.<bậc>`: `linh_khi` (hệ số nhân linh lực hấp thụ), `luong` (linh thạch mỗi tháng tu luyện), `dan` (`ma`, `moi_thang`, hoặc null), `pham_ban` (phẩm cao nhất cửa tiệm tông môn bán).
- `khao_hach.<bậc đích>`: `chu_ky` (tháng), `level` (tầng tối thiểu), `cong_hien` (tích lũy tối thiểu), `buoc` (danh sách ải: `do_bia` có `level`; `loi_dai` có `chenh_tang` là số tầng địch hơn ta mỗi trận; `bien_co` có `lua_chon` với `mat_cong_hien`, `mat_linh_thach`, `tran_chenh_tang`).

`bi_canh.json` (cổng bí cảnh) và khảo hạch chạy bằng `kich_ban` trong `tong_mon.json`: xem `PROMPT_5C_SO.md`.

`the_gioi.json` (nhiệm vụ, đấu tập, đổi cống hiến, địa điểm cấp Đại): xem `PROMPT_5C2.md`.
`dia_diem.hoi_sau` (không bắt buộc, mặc định `[1, 24]`): địa điểm thất bại thì ẩn ngẫu nhiên từng ấy tháng tu luyện.

## the_gioi.json, khóa "chan_truyen" (giai đoạn 5d, tùy chọn)
Không có khóa này thì Chân truyền chưa có đồ riêng (xem `PROMPT_5D.md`).
- `bao_kho_pham`, `tang_kinh_pham`: các phẩm Bảo Khố và Tàng Kinh Các của Chân truyền (được có Địa).
- `ban_menh.he_so_moi_canh_gioi`: chỉ số pháp bảo bản mệnh nhân (1 + số này × thứ tự cảnh giới từ 0). `ban_menh.cong_hien`: giá nhận chủ, chọn một lần.
- `tran_tong.ma`: mã pháp bảo Địa chỉ mượn (không đổi ở Bảo Khố, không rơi từ địa điểm Đại). `han_thang`: số tháng tu luyện được mượn. `cong_hien`: giá một lần mượn.
- Phù loại `ho_menh` (không có số trong `vat_pham.json`): thua trận thì không bị thương, không kết thù.

## Giai đoạn 5d-3, 5d-4 (Thánh tử, địa điểm Thiên)
Theo `PROMPT_5D2.md`. `the_gioi.json` > `dia_diem.moc` nhận thêm mã `thien_01..04` (địa điểm Thiên, cùng cơ chế Đại) và `cam_dia` (Cấm Địa Tổ Sư, chỉ Thánh tử, mốc là tầng địch gốc, kịch bản `dia_diem_cam_dia`). `tong_mon.json` > `khao_hach.<bậc>` bắt buộc có `bac.<bậc>` tương ứng.


## Giai đoạn 5e: cốt truyện nhân vật và kẻ thù tái xuất (`the_gioi.json`, hai khóa tùy chọn)

Theo `PROMPT_5E.md`. Không có khóa thì tính năng chưa mở.
- `cot_truyen`: `{"cot_truyen_01": {"loai", "gia_tri", "noi"}, ...}`. Mã là mã kịch bản (tệp cùng tên ở `kich_ban/`, cả `data/chi_so` và `data/noi_dung`). `loai` = `thang_nguoi` (`gia_tri` là tên địch đã thắng ít nhất một lần, như hiện ở Kẻ Thù Cũ), `thang_so` (`gia_tri` là tổng số trận đã thắng, số nguyên từ 1), `gap_npc` (`gia_tri` là mã NPC trong `npc.json` hoặc `chuong_1.json`, mở khi NPC đã xuất hiện, tức đạt bậc của chương). `noi` là mã địa điểm trên bản đồ nơi hiện nút (ví dụ `ngoai_mon`). Xem xong (kịch bản kết thúc, kết quả nào cũng vậy) thì không hiện lại; không tốn lượt; đang dưỡng thương thì chưa vào được.
- `tai_xuat`: `{"them_tang": số nguyên từ 0}`. Có khóa này thì sau khi kịch bản khảo hạch Nội môn, Chân truyền, Thánh tử kết thúc (đạt hay không), phản diện của chương đó (NPC `vai` = `phan_dien` trong `npc.json`) thành kẻ thù cũ ở Lịch Luyện, tầng = tầng người chơi + `them_tang`. Kẻ thù cũ đã đầy hoặc trùng tên thì bỏ qua.
- NPC chương 2 đến 4 nằm ở `data/noi_dung/tong_mon/npc.json` (chữ, không phải số liệu); kiểm tra bằng `python kiem_tra_tong_mon.py`.

## Giai đoạn 5f: Tông Môn Đại Bỉ (`dai_bi.json`, để trống = chưa mở)

Theo `PROMPT_5F.md`. Chữ ở `data/noi_dung/dai_bi/` (`loi_ke.json`, `vo_danh.json`; thiếu thì dùng lời mặc định).
- `chu_ky`: số tháng tu luyện giữa hai kỳ. Qua kỳ khi hấp thụ thì mở; nhiều kỳ trôi qua chỉ mở kỳ gần nhất; đang có kỳ dở thì kỳ mới bị bỏ.
- `so_nguoi`: lũy thừa của 2 (4 đến 64). Vòng 1 đo bia giữ nửa số người có tầng cao nhất, sau đó đấu loại trực tiếp.
- `tu_chat` + `npc`: NPC lõi có tầng gốc và tư chất; tầng ở kỳ k = gốc + tháng tu luyện / `thang_moi_tang` + ngẫu nhiên 0..`dao_dong` (cố định theo kỳ). Chỗ còn thiếu lấp bằng đệ tử vô danh, tầng = tầng người chơi + `vo_danh.lech`.
- `tran_npc`: xác suất thắng của trận giữa hai NPC (phần trăm) = `co_ban` + chênh tầng × `moi_tang`, kẹp `toi_thieu`..`toi_da`.
- `thuong.<nhãn>`: nhãn `vo_dich`, `top_2`, `top_4`, ... `top_<so_nguoi>` (bắt buộc đủ). Khóa tùy chọn: `cong_hien`, `linh_thach`, `tu_vi`, `danh_tieng`, `vat_pham` (danh sách mã). Không có phạt.
- Từ Ngoại môn trở lên được dự (đấu thật bằng đấu tập, thua không thương, không kết thù, không tốn lượt). Tạp dịch chỉ xem bảng xếp hạng ở Khảo Hạch Đài. Lịch sử các kỳ ở bảng `DaiBiKy`.

