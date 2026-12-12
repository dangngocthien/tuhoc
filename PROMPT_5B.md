# Prompt cho ChatGPT (giai đoạn 5b)

Gửi từng prompt, dán kết quả (chỉ phần JSON) vào đúng file, lưu UTF-8, rồi chạy:

```
python kiem_tra_chi_so.py
python kiem_tra_tong_mon.py
```

---

## Prompt 1: dán vào `data/chi_so/tong_mon.json`

Viết một file JSON hợp lệ (không chú thích, không giải thích, chỉ trả về JSON) đúng theo mô tả sau. Giữ nguyên tên khóa và mọi con số.

Đối tượng gốc có đúng các khóa:
- `thang_moi_luot`: 5
- `luot_toi_da`: 6
- `viec_vat`: đối tượng có `cong_hien`: [8, 12]
- `thu_mua_phan_tram`: 50
- `bac`: đối tượng có 2 khóa
  - `tap_dich`: `linh_khi` 1.0, `luong` 1, `dan` null, `pham_ban` "Phàm"
  - `ngoai_mon`: `linh_khi` 1.15, `luong` 4, `dan` là đối tượng {`ma`: "dan_kim_sang_pham", `moi_thang`: 12}, `pham_ban` "Hoàng"
- `khao_hach`: đối tượng có 1 khóa `ngoai_mon` gồm `chu_ky` 12, `level` 4, `cong_hien` 100, `buoc` là danh sách 3 phần tử theo thứ tự:
  1. `ma` "bia_da", `loai` "do_bia", `level` 4
  2. `ma` "quan_su", `loai` "bien_co", `lua_chon` là đối tượng:
     - `nhan_nhin`: {`mat_cong_hien`: 30}
     - `hoi_lo`: {`mat_linh_thach`: 40}
     - `doi_chat`: {`tran_chenh_tang`: 1}
  3. `ma` "loi_dai", `loai` "loi_dai", `chenh_tang`: [-1, 0]

---

## Prompt 2: dán vào `data/noi_dung/tong_mon/chuong_1.json`

Bạn viết nội dung cho một game tu tiên dạng chữ, văn phong tiên hiệp bằng tiếng Việt, ngắn gọn. Chỉ trả về một file JSON hợp lệ, không chú thích, không giải thích. Lời kể **không được có con số** (game tự tính). Người chơi xưng "ngươi".

Bối cảnh chương 1: người chơi là đệ tử Tạp dịch ở chân núi một tông môn, muốn thi lên Ngoại môn. Một quản sự chèn ép, nuốt điểm cống hiến của đệ tử.

Đối tượng gốc có đúng các khóa:

1. `dia_diem`: đối tượng, mỗi khóa là một chuỗi mô tả 1 đến 2 câu: `vu_cong_duong` (nơi nhận việc vặt), `khu_tap_dich` (nhà tập thể), `phuong_thi` (chợ do tông môn lập dưới chân núi), `khao_hach_dai` (đài thi), `tien_thanh` (thành trung lập), `son_mach` (núi rừng đi lịch luyện), `ngoai_mon` (động phủ đá lưng chừng núi).

2. `viec_vat`: danh sách 12 việc vặt, mỗi việc {`ten`: tên ngắn, `ket_qua`: 1 câu kể sau khi làm xong}. Ví dụ việc: gánh nước, bổ củi, chăm linh điền, quét Tàng Kinh Các.

3. `khao_hach`: {`ngoai_mon`: {
   - `ten`: tên kỳ khảo hạch
   - `do`: 2 đến 3 câu kể khi đỗ, được thăng lên Ngoại môn
   - `buoc`:
     - `bia_da`: {`ten`, `mo_ta`, `thanh_cong`, `that_bai`} (đặt tay lên bia đá đo tu vi)
     - `quan_su`: {`ten`, `mo_ta` (quản sự chặn đường đòi nuốt cống hiến trước khi ngươi lên đài), `lua_chon`: {
         `nhan_nhin`: {`nhan`: chữ trên nút, `ket_qua`},
         `hoi_lo`: {`nhan`, `ket_qua`},
         `doi_chat`: {`nhan`, `ket_qua` (khi thắng quản sự), `that_bai` (khi thua)}}}
     - `loi_dai`: {`ten`, `mo_ta`, `thanh_cong`, `that_bai`} (đấu lôi đài hai trận liền)
   }}

4. `npc`: danh sách đúng 3 nhân vật, mỗi người: `ma` (chữ thường không dấu), `ten`, `vai` (lần lượt "phan_dien", "dong_minh", "dan_duong"), `chuc_danh`, `tinh_cach`, `xung_ho`, `cau_cua_mieng`, `dieu_khong_noi`, `loi`: {`gap_lan_dau`: 1 đến 2 câu nói khi ngươi còn là Tạp dịch, `sau_thang_chuc`: 1 đến 2 câu nói sau khi ngươi lên Ngoại môn}. `phan_dien` chính là quản sự ở trên, `dan_duong` là người coi khảo hạch hoặc lão nhân chỉ đường, `dong_minh` là bạn cùng khu tạp dịch.

Không có nhân vật đạo lữ hay tình cảm nam nữ.
