# PROMPT 5D-3 và 5D-4 (Thánh tử, địa điểm Thiên) cho AI khác

Bạn viết **JSON** cho game tu tiên chữ (tiếng Việt, xưng "ngươi", lời kể cổ trang). Trả về từng đoạn JSON riêng, đúng tên tệp, không giải thích dài.
Cảnh giới theo tầng (level): Kim Đan tầng 9 = 27, Nguyên Anh tầng 1 = 28, Nguyên Anh tầng 9 = 36.
**Định dạng kịch bản và quy tắc chung:** như `PROMPT_5D.md` mục C (nút `lua_chon`, `dau`, `kiem_tra`, `ket_thuc`; lời kể không có chữ số hay ký hiệu; mỗi nút `lua_chon` có ít nhất một lựa chọn không `dieu_kien`).

## A. Thánh tử: thêm vào `data/chi_so/tong_mon.json`
1. `bac.thanh_tu` = `{"linh_khi", "luong", "dan", "pham_ban"}`: `linh_khi` lớn hơn Chân truyền (1.8), `luong` lớn hơn 24, `pham_ban` chỉ Phàm/Hoàng/Huyền.
2. `khao_hach.thanh_tu` = `{"chu_ky": 120, "level": 28, "cong_hien": <số lớn hơn 500>, "kich_ban": "khao_hach_thanh_tu"}`.

## B. Kịch bản khảo hạch Thánh tử (đã tạo rỗng)
`data/chi_so/kich_ban/khao_hach_thanh_tu.json` và `data/noi_dung/kich_ban/khao_hach_thanh_tu.json`. Ba chặng:
1. **Quyết chiến giữa các Chân truyền**: 3 đến 4 trận `dau` liên tiếp (chênh tầng tăng dần, ví dụ [0, 1, 2]); thua một trận là rớt. Có nhánh chọn đối thủ hoặc cách đánh bằng `lua_chon`.
2. **Nhận chủ Thánh khí**: thử thách tâm cảnh; qua thì nút có hiệu ứng `{"loai": "vat_pham", "ma": "<mã pháp bảo Địa có thật>"}`.
3. **Lễ sắc phong, nội phản chính biến**: biến cố cố định; người chơi chọn 2 đến 3 cách xử lý (cứng rắn, nhún nhường, tính kế); có thể có thêm một trận `dau` với kẻ phản bội.
Kết quả `ket_thuc` chỉ dùng `dat_top` (qua trọn vẹn, thưởng thêm `cong_hien`/`tu_vi`), `dat` (thăng Thánh tử), `truot` (không mất gì khác, chờ kỳ sau).

## C. Cấm Địa Tổ Sư (chỉ Thánh tử vào được)
Kịch bản nhiều vòng cùng luật với địa điểm cấp Đại (`dia_diem_dai_XX`; xem tệp `dia_diem_dai_01.json` làm mẫu: có `nut_that_bai`, một trận `dau` có `"boss": true`, kết quả `ket_thuc` là `thanh_cong`, `dai_thanh_cong` hoặc `that_bai`). Tên tệp: `dia_diem_cam_dia.json` (cả `data/chi_so/kich_ban/` và `data/noi_dung/kich_ban/`, đã tạo rỗng). Chủ đề: truyền thừa tổ sư, thử thách dành riêng cho Thánh tử; thắng thì nhận truyền thừa (có thể thêm hiệu ứng `tu_vi`, `cong_hien`), thắng rồi Cấm Địa biến mất.
Thêm vào `data/chi_so/the_gioi.json`, trong `dia_diem.moc`: `"cam_dia": <tầng địch gốc, 36 đến 45>`.

## D. Địa điểm cấp Thiên (4 địa điểm)
Dùng nội dung `data/noi_dung/su_kien/thien.json` đã có (mã `thien_01` đến `thien_04`). Với mỗi mã viết kịch bản nhiều vòng như mục C, tên tệp `dia_diem_thien_01.json` đến `dia_diem_thien_04.json` (cả hai thư mục, đã tạo rỗng). Khó hơn cấp Đại: địch theo tầng mốc cao hơn.
Thêm vào `data/chi_so/the_gioi.json`, trong `dia_diem.moc`: `"thien_01": 19, "thien_02": 21, "thien_03": 23, "thien_04": 25` (mốc là tầng người chơi phải đạt để địa điểm hiện, đồng thời là tầng địch gốc; chỉnh theo ý). Phần thưởng thắng là pháp bảo Địa (do code chọn), không viết trong kịch bản.

Cuối cùng người dùng chạy `python kiem_tra_chi_so.py`.
