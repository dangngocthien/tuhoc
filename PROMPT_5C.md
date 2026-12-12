# Prompt cho Antigravity (giai đoạn 5c-1): viết kịch bản khảo hạch Nội môn và bí cảnh

Dán toàn bộ phần dưới đường kẻ vào Antigravity. Mở sẵn repo này cho nó. Sau khi nó xong, tự chạy lại để chắc:

```
python kiem_tra_chi_so.py
```

---

Bạn là biên kịch cho một game tu tiên dạng chữ bằng tiếng Việt. Repo này đã có sẵn engine kịch bản; việc của bạn **chỉ là viết nội dung JSON**, không sửa bất kỳ file `.py`, `.md` hay file nào ngoài hai thư mục dưới đây.

**Yêu cầu quan trọng nhất: viết THẬT NHIỀU và THẬT DÀI.** Mỗi kịch bản phải đầy đặn, nhiều nút, nhiều nhánh, nhiều kết cục khác nhau. Không rút gọn, không viết "tương tự như trên", không để placeholder. Viết hết các tệp trong danh sách, rồi nếu còn sức thì thêm tệp mới (xem mục 6). Bạn không bị giới hạn số lượng, cứ viết dài.

## 1. Việc cần làm và nơi ghi

Mỗi kịch bản gồm **hai tệp cùng tên** (tên tệp là mã kịch bản):

- Cấu trúc: `data/chi_so/kich_ban/<ma>.json`
- Lời kể: `data/noi_dung/kich_ban/<ma>.json`

Các tệp sau **đã tồn tại nhưng đang trống**, hãy ghi nội dung vào cả hai thư mục cho từng mã:

| Mã | Loại | Độ dài tối thiểu |
|---|---|---|
| `khao_hach_noi_mon` | Khảo hạch thăng lên Nội môn | 20 đến 35 nút |
| `bi_canh_thuong_luyen_khi_01` đến `_08` | Bí cảnh **thường**, người chơi ở Luyện Khí | mỗi cái 8 đến 14 nút, 2 vòng chọn |
| `bi_canh_lon_luyen_khi_01` đến `_04` | Bí cảnh **lớn**, người chơi ở Luyện Khí | mỗi cái 35 đến 60 nút, 5 đến 6 vòng chọn |

Tên tệp quyết định loại (`khao_hach_*`, `bi_canh_thuong_*`, `bi_canh_lon_*`) và cảnh giới (`luyen_khi`), code về sau sẽ dựa vào tên. Đừng đổi tên.

## 2. Định dạng cấu trúc (`data/chi_so/kich_ban/<ma>.json`)

Kịch bản là **đồ thị các nút**. Người chơi đi từ `nut_dau`, mỗi nút dẫn tới nút khác, cuối cùng tới nút `ket_thuc`.

```json
{
  "nut_dau": "cua_hang",
  "nut": {
    "cua_hang": {
      "lua_chon": [
        {"ma": "tien_vao", "den": "gap_thu"},
        {"ma": "dung_linh_thach", "dieu_kien": {"linh_thach_min": 50},
         "hieu_ung": [{"loai": "linh_thach", "so": -30}], "den": "loi_phu"},
        {"ma": "tim_loi_khac", "den": [{"ti_le": 60, "den": "loi_phu"}, {"ti_le": 40, "den": "gap_thu"}]}
      ]
    },
    "gap_thu": {"dau": {"tran": [0, 1], "thang": "nhat_bao", "thua": "tron_thoat"}},
    "loi_phu": {"hieu_ung": [{"loai": "co", "ten": "biet_loi_phu"}],
                "lua_chon": [{"ma": "di_tiep", "den": "nhat_bao"}]},
    "nhat_bao": {"hieu_ung": [{"loai": "tu_vi", "so": 150}], "ket_thuc": "thanh_cong"},
    "tron_thoat": {"hieu_ung": [{"loai": "thuong", "so": 2}], "ket_thuc": "that_bai"}
  }
}
```

**Mỗi nút có đúng MỘT trong bốn loại:**

- `lua_chon`: danh sách lựa chọn người chơi bấm. Mỗi lựa chọn có `ma` (chuỗi a-z, 0-9, gạch dưới, duy nhất trong nút), `den`, và tùy chọn `dieu_kien`, `hieu_ung`.
- `dau`: `{"tran": [số, số, ...], "thang": den, "thua": den}`. Đánh liên tiếp các trận, **thua một trận là dừng và đi `thua`**, thắng hết thì đi `thang`. Mỗi số trong `tran` là **chênh lệch tầng của đối thủ so với người chơi**: 0 là ngang tầng, -1 yếu hơn một tầng, 1 mạnh hơn một tầng. Chỉ dùng từ -2 đến 3. Từ 2 trở lên là rất khó, chỉ dành cho trùm, và nên có cách chuẩn bị trước (cờ, vật phẩm đã nhặt) ở các nút trước đó.
- `kiem_tra`: `{"dieu_kien": {...}, "dung": den, "sai": den}`. Tự động rẽ nhánh theo điều kiện (không hỏi người chơi). Dùng để kiểm tra cờ đã nhặt, tầng, linh thạch, thương tích. **Mẹo ngẫu nhiên:** `"dieu_kien": {}` luôn đúng, nên `"dung": [{"ti_le": 50, "den": "a"}, {"ti_le": 50, "den": "b"}]` thành một cú tung xúc xắc.
- `ket_thuc`: tên kết quả (chuỗi). Chỉ dùng đúng các tên ở mục 4.

**`den`** là id nút (chuỗi), hoặc danh sách `[{"ti_le": số > 0, "den": id}, ...]` mà `ti_le` **cộng lại đúng 100**.

**`dieu_kien`** (mọi mục phải đúng cùng lúc, đều tùy chọn):
- `co`: danh sách cờ phải có. `khong_co`: danh sách cờ không được có.
- `level_min`: tầng tối thiểu (số nguyên 1 đến 81; Luyện Khí là tầng 1 đến 9, Trúc Cơ là 10 đến 18).
- `linh_thach_min`: linh thạch tối thiểu.
- `thuong_max`: thương tích tối đa trong kịch bản này (0 nghĩa là chưa bị thương).

**`hieu_ung`**: danh sách, đặt ở nút (áp dụng khi bước vào nút) hoặc ở lựa chọn (áp dụng khi bấm). Các loại hợp lệ:
- `{"loai": "co", "ten": "ten_co"}`: đặt cờ (a-z, 0-9, gạch dưới). Cờ chỉ sống trong một lần chạy kịch bản. Dùng cờ để các lựa chọn trước ảnh hưởng nút sau.
- `{"loai": "thuong", "so": n}`: cộng thương tích (số **tháng dưỡng thương**, cộng vào người chơi khi kịch bản kết thúc). `n` âm là chữa lành.
- `{"loai": "linh_thach", "so": n}`, `{"loai": "cong_hien", "so": n}`, `{"loai": "tu_vi", "so": n}`: số nguyên, âm là mất.
- `{"loai": "vat_pham", "ma": "ma_vat_pham"}`: tặng một vật phẩm. **Mã phải có thật** trong `data/noi_dung/vat_pham/` (`phap_bao.json`, `phu.json`, `tran_phap.json`, `dan_duoc.json`). Hãy mở các tệp đó và chỉ dùng mã có sẵn, đừng bịa mã.

### Bắt buộc về thiết kế (engine sẽ báo lỗi nếu sai)

1. Mọi nút phải **tới được** từ `nut_dau` (không nút mồ côi).
2. Từ mọi nút phải có đường dẫn tới một `ket_thuc` (không nút cụt).
3. **Không được có vòng lặp chỉ gồm các nút `dau` và `kiem_tra`** nối nhau. Muốn quay lại thì chèn một nút `lua_chon` vào vòng.
4. **Mỗi nút `lua_chon` phải có ít nhất một lựa chọn KHÔNG có `dieu_kien`**, nếu không người chơi có thể bị kẹt. Các lựa chọn còn lại tùy ý có điều kiện (ví dụ lựa chọn đặc biệt chỉ mở khi có cờ hoặc đủ tầng, đủ linh thạch).

## 3. Định dạng lời kể (`data/noi_dung/kich_ban/<ma>.json`)

```json
{
  "ten": "Hang Động Vô Danh",
  "nut": {
    "cua_hang": {
      "loi_ke": "Cửa hang ... (hai đến năm câu)",
      "nhan": {"tien_vao": "Cứ thế bước vào", "dung_linh_thach": "Bỏ linh thạch mua đường", "tim_loi_khac": "Tìm lối khác"}
    },
    "gap_thu": {"loi_ke": "Trước khi đánh ...", "thang": "Sau khi thắng ...", "thua": "Sau khi thua ..."},
    "loi_phu": {"loi_ke": "...", "nhan": {"di_tiep": "Đi tiếp"}},
    "nhat_bao": {"loi_ke": "..."},
    "tron_thoat": {"loi_ke": "..."}
  }
}
```

- `ten`: tên hiển thị của kịch bản.
- `nut`: **phải có lời kể cho đúng mọi nút** trong tệp cấu trúc (không thiếu, không thừa).
- Mọi nút có `loi_ke`. Nút `dau` thêm `thang` và `thua`. Nút `kiem_tra` thêm `dung` và `sai`. Nút `lua_chon` thêm `nhan`: từ điển `{ma_lua_chon: nhãn nút bấm}` phủ **đúng mọi lựa chọn** của nút đó.
- `nhan` ngắn (tối đa khoảng 8 từ), dạng hành động, để người chơi thấy rõ lựa chọn nào liều, lựa chọn nào an toàn.

## 4. Tên kết quả `ket_thuc` (chỉ dùng đúng các tên này)

- Khảo hạch (`khao_hach_*`): `dat_top` (đạt, xếp hạng cao nhất), `dat` (đạt), `truot` (trượt). Phải có cả ba, và ít nhất hai đường khác nhau dẫn tới `truot`.
- Bí cảnh (`bi_canh_*`): `dai_thanh_cong` (trọn vẹn nhất, thưởng lớn), `thanh_cong`, `hoa` (hòa vốn, không được không mất), `that_bai`. Bí cảnh thường có ít nhất `thanh_cong` và `that_bai`; bí cảnh lớn phải đủ cả bốn, và nên có **nhiều nút kết thúc khác nhau cho cùng một tên kết quả** (ví dụ ba cách khác nhau để `thanh_cong`), mỗi cách một đoạn kết kể khác nhau.

## 5. Luật nội dung

- Văn phong tiên hiệp, tiếng Việt, người chơi xưng **"ngươi"**. Lời kể hấp dẫn, có hình ảnh, không sáo rỗng, mỗi nút 2 đến 5 câu (bí cảnh lớn và nút cao trào có thể dài hơn).
- **TUYỆT ĐỐI KHÔNG có chữ số nào trong lời kể và nhãn** (không "3 con", không "100 linh thạch"). Viết bằng chữ: "ba con", "một nén hương". Con số do game tự tính, engine sẽ báo lỗi nếu thấy chữ số.
- Không nêu tên tu vi cụ thể kiểu "tầng 5" hay số lượng thưởng trong lời kể; chỉ kể bằng hình ảnh ("linh khí tràn vào kinh mạch", "túi linh thạch nặng trĩu").
- Mỗi kịch bản có **chủ đề và bối cảnh riêng, không trùng nhau**. Gợi ý chủ đề: cổ mộ kiếm tu, hang yêu thú, dược viên bỏ hoang, kiếm trủng, tàn tích một tông môn đã diệt, đầm lầy độc khí, băng cốc, núi lửa, thư viện cổ, khe nứt không gian, chiến trường cổ, thành ma, đảo nổi, giếng cổ, vườn linh hoa bị phong ấn, lò luyện đan bỏ lại... Bạn tự nghĩ thêm.
- Cân nhắc "được và mất" ở mọi lựa chọn: lựa chọn liều thì thưởng cao nhưng rủi ro cao; lựa chọn an toàn thì thưởng thấp. Có lựa chọn ẩn chỉ mở khi có cờ (nhặt manh mối trước đó) hoặc đủ linh thạch/tầng. Cho người chơi thấy hệ quả của việc chọn trước đó (qua cờ), đừng để các nhánh rời rạc.
- Đọc `data/noi_dung/tong_mon/chuong_1.json` để nắm bối cảnh tông môn và giọng văn, giữ nhất quán (không bắt buộc dùng lại tên NPC). Khảo hạch Nội môn nên có quản sự, đồng môn, phe phái, hối lộ, ám sát, lôi đài.

### Gợi ý cân bằng số liệu (người chơi Luyện Khí; tu vi cần để lên một tầng khoảng 200 đến 500)

| Loại | Bí cảnh thường | Bí cảnh lớn / khảo hạch |
|---|---|---|
| `tu_vi` thưởng | 60 đến 250 | 300 đến 1200 (kết cục tốt nhất) |
| `linh_thach` thưởng | 20 đến 120 | 150 đến 600 |
| `cong_hien` thưởng | 5 đến 30 | 30 đến 150 |
| Phạt `linh_thach` | -10 đến -60 | -40 đến -200 |
| Phạt `tu_vi` | -20 đến -80 | -100 đến -400 |
| `thuong` | 1 đến 3 (nhẹ) | 3 đến 10 (nặng); tối đa khoảng 12 |

- Vật phẩm: bí cảnh thường chỉ phẩm Phàm và Hoàng; bí cảnh lớn có thể Huyền; **phẩm Địa chỉ xuất hiện ở kết cục tốt nhất (`dai_thanh_cong` hoặc `dat_top`), tối đa một món mỗi kịch bản**. Xem trường phẩm trong các tệp vật phẩm để biết mã nào thuộc phẩm nào. Đa dạng vật phẩm giữa các kịch bản.
- Đặt phần thưởng chính ở các nút `ket_thuc` (hoặc ngay trước đó), phần phạt ở nút thất bại. Kết cục `that_bai` nên đau nhưng không tuyệt vọng (mất ít tu vi, thương vài tháng, không bao giờ mất sạch).
- Đừng cho trùm có chênh lệch tầng từ 2 trở lên ở kịch bản thường. Ở bí cảnh lớn, trùm cuối chênh lệch 1 đến 2 là hợp lý, và nếu người chơi đã gom đủ cờ chuẩn bị thì có thể đổi sang đối thủ yếu hơn (qua `kiem_tra` theo cờ).

## 6. Bố cục gợi ý

**Bí cảnh lớn (5 đến 6 vòng chọn):** mở đầu (cổng, cảnh tượng) → vòng một (chọn lối đi, mỗi lối dẫn tới sự kiện riêng) → vòng hai (gặp người/vật, mặc cả, kết minh hoặc đối đầu) → vòng ba (cạm bẫy hoặc nghi thức, có `kiem_tra` theo cờ) → vòng bốn (một trận đánh `dau` nhiều trận, thua thì rẽ sang đường thoát thân) → vòng năm (bí mật lớn: lựa chọn khó, được gì mất nấy) → trùm hoặc cao trào → nhiều nút kết cục. Các nhánh có thể gặp lại nhau ở những nút chung để khỏi phình, nhưng mỗi nhánh phải có ít nhất một nút riêng.

**Bí cảnh thường (1 đến 2 vòng chọn):** mở đầu → một hai lựa chọn → một sự kiện (có thể có trận) → kết thúc.

**Khảo hạch Nội môn:** ba phần nối tiếp: (1) điều kiện và nghi thức mở đầu: quản sự nói luật, Luyện Khí đại viên mãn là yêu cầu; (2) vòng đối nhân xử thế: phe phái lôi kéo hoặc đe dọa, có thể nhận hối lộ, kết minh hay từ chối, mỗi lựa chọn đặt cờ; (3) lôi đài tranh Top: nhiều trận `dau` liên tiếp, độ khó tăng dần, có biến cố ám sát (gài bẫy trước hoặc trong lúc đánh), cờ đã đặt trước đó thay đổi đối thủ hoặc mở lựa chọn ẩn. Kết thúc: `dat_top` hoặc `dat` hoặc `truot` với nhiều lý do khác nhau.

**Thêm tệp mới:** nếu đã viết hết danh sách, hãy thêm kịch bản mới với cùng quy ước tên (`bi_canh_thuong_luyen_khi_09`, `bi_canh_lon_luyen_khi_05`, ... hoặc `bi_canh_thuong_truc_co_01`, `bi_canh_lon_truc_co_01`... với `level_min` từ 10 trở lên) và luôn tạo đủ **cả hai tệp** cùng tên. Càng nhiều càng tốt, nhưng chất lượng mỗi kịch bản phải giữ như nhau.

## 7. Tự kiểm tra

Sau khi viết xong (và sau mỗi vài tệp), chạy:

```
python kiem_tra_chi_so.py
```

Nó in ra từng lỗi cụ thể (nút trỏ sai, nút cụt, thiếu lời kể, có chữ số, mã vật phẩm lạ...). **Sửa tới khi báo "không phát hiện lỗi".** Không được bàn giao khi còn lỗi. Chỉ sửa tệp JSON nội dung; nếu bạn nghĩ engine thiếu một khả năng, hãy ghi vào phần báo cáo cuối thay vì tự sửa code.

Báo cáo cuối: liệt kê mã từng kịch bản đã viết, số nút của mỗi kịch bản, và những chỗ bạn muốn tôi cân nhắc.
