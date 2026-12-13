"""Mô phỏng cân bằng: một người học mỗi ngày với độ khó ngẫu nhiên cho tới khi lên Thánh tử.

Chạy: python mo_phong_can_bang.py [--so-lan 300] [--seed 1] [--ngay-min 1] [--ngay-max 10]
Chỉ in báo cáo gọn (khoảng 40 dòng); dán báo cáo này cho AI nhận xét, đừng đưa code hay JSON.

Dùng đúng hàm và số liệu thật trong game/ và data/chi_so/. Giả định của người chơi mô phỏng
(đổi ở đây nếu muốn thử cách chơi khác):
- Mỗi ngày làm xong tổng `độ khó` ngẫu nhiên đều trong [ngay-min, ngay-max] rồi hấp thụ ngay; đột phá ngay khi đủ.
- Linh căn quay một lần, nhận luôn. Công pháp: mua loại tu luyện hợp hệ, phẩm cao nhất hợp cảnh giới (tối đa Huyền,
  vì Địa không bán), mua ngay khi đủ linh thạch. Không pháp bảo, phù, trận pháp, đan dược (chỉ số trần: hơi bi quan).
- Sự kiện 5 tháng: cơ duyên chọn "Xông vào", sự kiện thường chọn ngẫu nhiên.
- Tạp dịch: mọi lượt tông môn làm việc vặt. Từ Ngoại môn: mọi lượt làm Nhiệm Vụ Đường mức "Vừa" (đánh thật bằng
  combat.dau_tap; thua thì dưỡng thương, lúc đó không nhận nhiệm vụ).
- Khảo hạch Ngoại môn: đánh lôi đài thật. Nội môn, Chân truyền, Thánh tử là kịch bản nhiều bước nên chỉ tính xác
  suất đậu cố định `--ti-le-kich-ban`. Cống hiến tính theo tích lũy, không bị trừ.
"""
import argparse
import random

from game import chi_so, combat, cong_phap as cph, cultivation as cv, linh_can as lc
from game import su_kien as sk, the_gioi as tg, tong_mon as tm

HE_5 = ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")
PHAM_TOI_DA = "Huyền"


class NguoiChoi:
    def __init__(self, rng, d, ti_le_kich_ban):
        self.rng, self.ti_le_kich_ban = rng, ti_le_kich_ban
        self.realms, self.roots, self.stats, self.cfg, self.su_kien, ds_cp, self.nhiem_vu = d
        ten = [r["name"] for r in self.realms]
        self.pham = [p for p in cph.PHAM][: list(cph.PHAM).index(PHAM_TOI_DA) + 1]
        self.pham_canh = {p: ten.index(cph.PHAM[p]["canh_gioi"]) for p in self.pham}
        self.can = lc.quay(self.roots, rng)
        # công pháp tu luyện hợp hệ của mỗi phẩm (ưu tiên đúng hệ hơn hệ Vô)
        self.mua = {}
        for p in self.pham:
            ok = [c for c in ds_cp.values() if c["pham"] == p and c["phai"] == "tu_luyen" and cph.hop_he(c, self.can)]
            ok.sort(key=lambda c: c["he"] == cph.VO_HE)
            if ok:
                self.mua[p] = ok[0]
        self.so_huu = []
        self.level, self.tu_vi, self.bao_hiem = 1, 0, 0
        self.linh_thach = self.thang = self.ngay = self.thuong = 0
        self.chuc_vi, self.cong_hien, self.luot, self.thang_luot, self.thang_su_kien = "tap_dich", 0, 0, 0, 0
        self.moc, self.truot_dot_pha, self.truot_kh = {}, [0] * len(self.realms), {}

    def ghi(self, ten):
        self.moc.setdefault(ten, (self.ngay, self.thang))

    def canh(self):
        return cv.vi_tri(self.level, self.realms)[0]

    def cp(self):
        ok = [c for c in self.so_huu if cph.du_canh_gioi(c, self.canh(), self.realms)]
        return max(ok, key=lambda c: c["he_so"], default=None)

    def mua_cp(self):
        """Phẩm cao nhất hợp cảnh giới; mua khi đủ linh thạch và tốt hơn cái đang dùng."""
        p = max((p for p in self.pham if self.pham_canh[p] <= self.canh()), key=lambda p: self.pham_canh[p])
        c, hien = self.mua.get(p), self.cp()
        if c and c not in self.so_huu and self.linh_thach >= c["gia"] and (not hien or c["he_so"] > hien["he_so"]):
            self.linh_thach -= c["gia"]
            self.so_huu.append(c)
            self.ghi(f"mua_{p}")

    def dau(self, chenh):
        """Một trận đấu tập thật ở tầng lệch `chenh` so với ta. Trả về (thắng, địch)."""
        level = max(1, min(cv.max_level(self.realms), self.level + chenh))
        cp = self.cp()
        ta = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(self.stats, self.level, self.canh(), self.can, cp)}
        ta["he"] = cp["he"] if cp else "Vô"
        return combat.dau_tap(ta, self.stats, level, cv.vi_tri(level, self.realms)[0],
                              [x["ti_le"] for x in self.roots["bac"]], "x", self.rng.choice(HE_5), self.rng)

    def dot_pha(self):
        while cv.cho_dot_pha(self.level, self.tu_vi, self.realms):
            i = self.canh()
            if sk.thu_dot_pha(self.level, self.realms, self.bao_hiem, self.rng):
                self.level, self.tu_vi = cv.dot_pha(self.level, self.tu_vi, self.realms)
                self.bao_hiem = 0
                self.ghi(f"canh_{i + 1}")
            else:
                self.tu_vi -= min(self.tu_vi, sk.tu_vi_mat_khi_truot(self.level, self.realms))
                self.bao_hiem += sk.BAO_HIEM
                self.truot_dot_pha[i] += 1
                return

    def su_kien_moi(self):
        cho = sk.chon_su_kien(self.su_kien, [], self.rng)
        if not cho:
            return
        chon = "xong" if cho["loai"] == "co_duyen" else str(self.rng.randrange(len(sk.tim(self.su_kien, cho)["lua_chon"])))
        kq = sk.giai_quyet(self.su_kien, cho, chon, self.level, self.tu_vi, self.linh_thach, self.realms, self.rng)
        if kq["d_tu_vi"] > 0:
            self.level, self.tu_vi, _ = cv.cong_tu_vi(self.level, self.tu_vi, kq["d_tu_vi"], self.realms)
        else:
            self.tu_vi = max(0, self.tu_vi + kq["d_tu_vi"])
        self.linh_thach = max(0, self.linh_thach + kq["d_linh_thach"])

    def khao_hach(self, dich):
        if dich == "ngoai_mon":
            b = next(b for b in self.cfg["khao_hach"][dich]["buoc"] if b["loai"] == "loi_dai")
            qua = self.dau(self.rng.randint(*b["chenh_tang"]))[0]
        else:
            qua = self.rng.random() < self.ti_le_kich_ban
        if qua:
            self.chuc_vi = dich
            self.ghi(f"bac_{dich}")
        else:
            self.truot_kh[dich] = self.truot_kh.get(dich, 0) + 1

    def lam_viec(self):
        """Dùng một lượt tông môn; False nếu không dùng được (đang dưỡng thương)."""
        if self.chuc_vi == "tap_dich":
            self.cong_hien += self.rng.randint(*self.cfg["viec_vat"]["cong_hien"])
        elif self.thuong:
            return False
        else:
            muc = self.nhiem_vu
            thang, d = self.dau(muc["chenh_tang"])
            if thang:
                self.cong_hien += self.rng.randint(*muc["cong_hien"])
                self.linh_thach += self.rng.randint(*muc["linh_thach"])
            else:
                self.thuong = combat.thang_duong_thuong(d["level"] - self.level)
        self.luot -= 1
        return True

    def qua_ngay(self, diem):
        self.ngay += 1
        self.mua_cp()
        bac, cp = self.cfg["bac"][self.chuc_vi], self.cp()
        nhan = cv.linh_luc_nhan(cv.linh_luc_viec(diem), self.can["he_so"], (cp["he_so"] if cp else 1.0) * bac["linh_khi"])
        self.level, self.tu_vi, _ = cv.cong_tu_vi(self.level, self.tu_vi, nhan, self.realms)
        thang_truoc, self.thang = self.thang, self.thang + diem
        self.linh_thach += diem * (1 + bac["luong"])
        self.thuong = max(0, self.thuong - diem)
        self.dot_pha()
        self.thang_su_kien += diem
        while self.thang_su_kien >= sk.THANG_MOI_SU_KIEN:
            self.thang_su_kien -= sk.THANG_MOI_SU_KIEN
            self.su_kien_moi()
        self.luot, self.thang_luot = tm.cong_luot(self.cfg, self.luot, self.thang_luot, diem)
        dich = tm.mo_ky(self.cfg, self.chuc_vi, self.level, self.cong_hien, thang_truoc, self.thang)
        if dich:
            self.khao_hach(dich)
        while self.luot and self.lam_viec():
            pass
        for b, kh in self.cfg["khao_hach"].items():
            if self.level >= kh["level"]:
                self.ghi(f"du_level_{b}")
            if self.cong_hien >= kh["cong_hien"]:
                self.ghi(f"du_cong_hien_{b}")


def phan_vi(ds, p):
    return ds[min(len(ds) - 1, int(p * len(ds)))]


def dong(ten, ds):
    if not ds:
        return f"{ten:<28}{'chưa tới':>9}"
    ds = sorted(ds)
    return f"{ten:<28}{phan_vi(ds, .1):>9.0f}{phan_vi(ds, .5):>9.0f}{phan_vi(ds, .9):>9.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so-lan", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--ngay-min", type=int, default=1)
    ap.add_argument("--ngay-max", type=int, default=10)
    ap.add_argument("--ti-le-kich-ban", type=float, default=0.7)
    ap.add_argument("--toi-da-nam", type=int, default=100)
    a = ap.parse_args()
    cfg = tm.load()
    if not cfg:
        raise SystemExit("Tông môn chưa mở (data/chi_so/tong_mon.json trống), không có gì để mô phỏng.")
    d = (cv.load_realms(), lc.load_roots(), chi_so.load_stats(), cfg, sk.load_su_kien()[0],
         cph.load_cong_phap()[0], tg.load()["nhiem_vu"][1])
    ten_canh = [r["name"] for r in d[0]]
    ket = []
    for k in range(a.so_lan):
        rng = random.Random(a.seed * 100003 + k)
        n = NguoiChoi(rng, d, a.ti_le_kich_ban)
        while n.chuc_vi != "thanh_tu" and n.ngay < a.toi_da_nam * 365:
            n.qua_ngay(rng.randint(a.ngay_min, a.ngay_max))
        ket.append(n)

    def ngay(ten, lay=0):
        return [n.moc[ten][lay] for n in ket if ten in n.moc]

    bac = list(tm.BAC[1:])
    print(f"MÔ PHỎNG {a.so_lan} lần, độ khó mỗi ngày {a.ngay_min}-{a.ngay_max}, đậu kịch bản {a.ti_le_kich_ban:.0%}, "
          f"seed {a.seed}")
    xong = sum(n.chuc_vi == "thanh_tu" for n in ket)
    print(f"Lên được Thánh tử trong {a.toi_da_nam} năm: {xong}/{a.so_lan}\n")
    print(f"{'NGÀY HỌC':<28}{'p10':>9}{'p50':>9}{'p90':>9}   (365 ngày = 1 năm)")
    for i in range(1, 4):
        print(dong(f"Vào {ten_canh[i]}", ngay(f"canh_{i}")))
    for b in bac:
        print(dong(f"Thăng {tm.TEN_BAC[b]}", ngay(f"bac_{b}")))
    print(f"\n{'THÁNG TU LUYỆN':<28}{'p10':>9}{'p50':>9}{'p90':>9}")
    print(dong("Thăng Thánh tử", ngay("bac_thanh_tu", 1)))
    print(f"\nĐIỂM NGHẼN THĂNG CHỨC (tháng tu luyện p50; chờ = thăng − đủ điều kiện muộn hơn)")
    print(f"{'bậc':<14}{'đủ level':>9}{'đủ c.hiến':>10}{'thăng':>8}{'chờ':>7}{'trượt TB':>10}")
    for b in bac:
        lv, ch, th = ngay(f"du_level_{b}", 1), ngay(f"du_cong_hien_{b}", 1), ngay(f"bac_{b}", 1)
        cho = [n.moc[f"bac_{b}"][1] - max(n.moc[f"du_level_{b}"][1], n.moc[f"du_cong_hien_{b}"][1])
               for n in ket if f"bac_{b}" in n.moc]
        m = lambda ds: f"{sorted(ds)[len(ds) // 2]:.0f}" if ds else "-"
        tb = sum(n.truot_kh.get(b, 0) for n in ket) / len(ket)
        print(f"{tm.TEN_BAC[b]:<14}{m(lv):>9}{m(ch):>10}{m(th):>8}{m(cho):>7}{tb:>10.2f}")
    print("\nĐỘT PHÁ: số lần trượt trung bình và công pháp")
    for i in range(3):
        tb = sum(n.truot_dot_pha[i] for n in ket) / len(ket)
        p = list(cph.PHAM)[i]
        cho = [n.moc[f"mua_{p}"][1] - n.moc[f"canh_{i}"][1] for n in ket if i and f"mua_{p}" in n.moc]
        mua = f"mua công pháp {p} sau khi vào cảnh giới: " + (
            f"{sorted(cho)[len(cho) // 2]:.0f} tháng (p50)" if cho else ("(từ đầu game)" if not i else "chưa mua"))
        print(f"  {ten_canh[i]} -> {ten_canh[i + 1]}: trượt TB {tb:.2f} | {mua}")
    print("\nTHEO LINH CĂN (ngày học p50 tới Thánh tử)")
    for s in sorted({n.can["sao"] for n in ket}):
        ds = sorted(n.moc["bac_thanh_tu"][0] for n in ket if n.can["sao"] == s and "bac_thanh_tu" in n.moc)
        ten = next(n.can["ten"] for n in ket if n.can["sao"] == s)
        print(f"  {ten:<20}{len(ds):>4} lần  {phan_vi(ds, .5) if ds else '-':>7}")


if __name__ == "__main__":
    main()
