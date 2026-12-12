# Số liệu 5c-1: khảo hạch Nội môn và bí cảnh

Dán tay (hoặc đưa file này cho AI khác), rồi chạy `python kiem_tra_chi_so.py`.

## 1. `data/chi_so/bi_canh.json` (đang trống)

```json
{
  "chu_ky": 5,
  "ti_le_xuat_hien": 40,
  "ti_le_lon": 20,
  "ton_tai": 1,
  "toi_da_cong": 3
}
```

Cứ `chu_ky` tháng tu luyện thử mở cổng một lần với tỉ lệ `ti_le_xuat_hien`%; cổng mở ra có `ti_le_lon`% là đại bí cảnh.
`ton_tai` là số tháng cổng còn mở. `toi_da_cong` là số cổng cùng lúc.

## 2. `data/chi_so/tong_mon.json` (thêm vào, giữ nguyên phần cũ)

Trong `"bac"`, thêm sau `"ngoai_mon"`:

```json
"noi_mon": {
  "linh_khi": 1.4,
  "luong": 10,
  "dan": { "ma": "dan_kim_sang_pham", "moi_thang": 6 },
  "pham_ban": "Huyền"
}
```

Trong `"khao_hach"`, thêm sau `"ngoai_mon"`:

```json
"noi_mon": {
  "chu_ky": 36,
  "level": 9,
  "cong_hien": 250,
  "kich_ban": "khao_hach_noi_mon"
}
```
