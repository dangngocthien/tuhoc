# 5c-2: số liệu và nội dung cần dán

Sau khi dán, chạy `python kiem_tra_chi_so.py`.

## 1. `data/chi_so/the_gioi.json` (đang trống, để trống thì 5c-2 chưa mở)

```json
{
  "nhiem_vu": [
    {"ten": "Dễ", "chenh_tang": -2, "cong_hien": [20, 30], "linh_thach": [10, 20]},
    {"ten": "Vừa", "chenh_tang": -1, "cong_hien": [35, 50], "linh_thach": [25, 40]},
    {"ten": "Khó", "chenh_tang": 1, "cong_hien": [60, 80], "linh_thach": [50, 80]}
  ],
  "dien_vo": [
    {"ten": "Đấu sư đệ", "chenh_tang": -1, "cong_hien": [4, 6], "danh_tieng": 1},
    {"ten": "Đấu đồng lứa", "chenh_tang": 0, "cong_hien": [7, 10], "danh_tieng": 2},
    {"ten": "Đấu sư huynh", "chenh_tang": 1, "cong_hien": [12, 16], "danh_tieng": 3}
  ],
  "bao_kho": {"he_so_gia": 0.5, "pham": ["Hoàng", "Huyền"]},
  "tang_kinh": {"he_so_gia": 0.5, "pham": {"ngoai_mon": ["Phàm"], "noi_mon": ["Phàm", "Hoàng", "Huyền"]}},
  "dia_diem": {
    "moc": {"dai_01": 10, "dai_02": 12, "dai_03": 14, "dai_04": 16, "dai_05": 18},
    "thuong_phap_bao": "Địa"
  }
}
```

- `chenh_tang`: đối thủ hơn (dương) hay kém (âm) bạn mấy tầng.
- `he_so_gia`: giá cống hiến = giá linh thạch × hệ số.
- `moc`: tầng để địa điểm hiện lên (10 là Trúc Cơ sơ kỳ). `thuong_phap_bao`: phẩm pháp bảo thưởng, `null` là không thưởng.

## 2. `data/noi_dung/tong_mon/nhiem_vu.json` (đang trống, không bắt buộc)

Đưa đoạn sau cho ChatGPT rồi dán kết quả vào:

> Viết một mảng JSON gồm 30 mẫu nhiệm vụ treo thưởng cho đệ tử tông môn trong game tu tiên chữ, tiếng Việt, người chơi xưng "ngươi". Mỗi mục: {"ten": "tên nhiệm vụ", "mo_ta": "một hai câu: đi đâu, làm gì", "thang": "một câu kết khi thành công", "thua": "một câu kết khi thất bại"}. Đa dạng: săn yêu thú, hộ tống, khai thác linh khoáng, truy bắt đạo tặc, tìm linh dược. Mọi nhiệm vụ đều có giao đấu nhưng không nêu tên kẻ địch cụ thể. Không dùng chữ số. Chỉ trả về JSON.
