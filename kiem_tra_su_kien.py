"""Chạy sau khi dán nội dung vào data/noi_dung/su_kien/*.json:  python kiem_tra_su_kien.py"""
import sys

from game import su_kien as sk

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CAN = {"thuong": 10, "tieu": 8, "trung": 6, "dai": 5, "thien": 4, "dot_pha": 8}
BIEN_THE = {"tieu": 3, "trung": 3, "dai": 1, "thien": 1}

data, loi = sk.load_su_kien()
canh_bao = []
for ten, ds in data.items():
    ma = [m["ma"] for m in ds]
    canh_bao += [f"{ten}: trùng mã {x}" for x in sorted({x for x in ma if ma.count(x) > 1})]
    for m in ds:
        if ten in BIEN_THE and len(m["bien_the"]) != BIEN_THE[ten]:
            canh_bao.append(f"{m['ma']}: có {len(m['bien_the'])} biến thể, cần {BIEN_THE[ten]}")
    print(f"{ten}: {len(ds)}/{CAN[ten]}")
cg = {m["canh_gioi"] for m in data["dot_pha"]}
thieu = [r for r in ("Trúc Cơ", "Kim Đan", "Nguyên Anh", "Hóa Thần", "Luyện Hư", "Hợp Thể", "Đại Thừa", "Độ Kiếp") if r not in cg]
if data["dot_pha"] and thieu:
    canh_bao.append("dot_pha thiếu: " + ", ".join(thieu))
for dong in canh_bao:
    print("CẢNH BÁO:", dong)
for dong in loi:
    print("LỖI (bị bỏ qua):", dong)
if not (canh_bao or loi):
    print("Không phát hiện lỗi.")
