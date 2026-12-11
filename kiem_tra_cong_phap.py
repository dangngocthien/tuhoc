"""Chạy sau khi dán nội dung vào data/noi_dung/cong_phap/*.json:  python kiem_tra_cong_phap.py"""
import sys

from game import cong_phap as cp

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ds, loi = cp.load_cong_phap()
canh_bao = []
for m in ds.values():
    chuan = cp.PHAM[m["pham"]]
    he_so = chuan["vo"] if m["he"] == cp.VO_HE else chuan[m["phai"]]
    if m["he_so"] != he_so:
        canh_bao.append(f"{m['ma']}: he_so {m['he_so']}, chuẩn là {he_so}")
    if m["gia"] != chuan["gia"]:
        canh_bao.append(f"{m['ma']}: gia {m['gia']}, chuẩn là {chuan['gia']}")
ten = [m["ten"] for m in ds.values()]
canh_bao += [f"trùng tên: {t}" for t in sorted({t for t in ten if ten.count(t) > 1})]

for pham in cp.PHAM:
    nhom = [m for m in ds.values() if m["pham"] == pham]
    thieu = [f"{he}/{cp.PHAI[phai]}" for he in cp.HE if he != cp.VO_HE for phai in cp.PHAI
             if not any(m["he"] == he and m["phai"] == phai for m in nhom)]
    if not any(m["he"] == cp.VO_HE for m in nhom):
        thieu.append("Vô hệ")
    print(f"{pham}: {len(nhom)}/21" + (f"  còn thiếu: {', '.join(thieu)}" if thieu and nhom else ""))

for dong in loi:
    print("LỖI (bị bỏ qua):", dong)
for dong in canh_bao:
    print("LƯU Ý:", dong)
if not loi and not canh_bao:
    print("Không phát hiện lỗi.")
