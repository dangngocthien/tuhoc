"""Chạy sau khi chỉnh số liệu trong data/chi_so/:  python kiem_tra_chi_so.py"""
import sys

from game import cau_hinh

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

loi = cau_hinh.kiem_tra_tat_ca()
for dong in loi:
    print("LỖI:", dong)
print(f"Có {len(loi)} lỗi." if loi else f"Đủ {len(cau_hinh.KIEM)} file chỉ số, không phát hiện lỗi.")
sys.exit(1 if loi else 0)
