"""Tổng hợp âm thanh trận đấu vào static/am_thanh/tran/ (công cụ ngoài, web không cần; cần numpy).

  python tao_am_thanh.py

Mỗi chiêu một tệp, cú nổ nằm đúng giây trúng đòn (meta.impact trong static/pixelfx/fx/dien_vo/chieu.js).
Muốn dùng tiếng thu thật thì chép đè tệp .wav cùng tên.
"""
import wave
from pathlib import Path

import numpy as np

SR = 22050
RA = Path(__file__).parent / "static" / "am_thanh" / "tran"
rng = np.random.default_rng(7)


def tg(d):
    return np.arange(int(d * SR)) / SR


def bao(n, len_=0.005, tat=3.0):
    """Đường bao: lên nhanh trong `len_` giây rồi tắt dần."""
    t = np.arange(n) / SR
    d = n / SR
    return np.minimum(1, t / max(len_, 1e-4)) * np.exp(-tat * t / d) * np.minimum(1, (d - t) / 0.02)


def phong(x, n):
    """Đường cong tần số: (đầu, cuối) theo hàm mũ."""
    a, b = x if isinstance(x, tuple) else (x, x)
    return a * (b / a) ** np.linspace(0, 1, n)


def am(d, f, tat=3.0, len_=0.005, hai=(1,)):
    n = int(d * SR)
    pha = 2 * np.pi * np.cumsum(phong(f, n)) / SR
    y = sum(k * np.sin((i + 1) * pha) for i, k in enumerate(hai))
    return y / sum(hai) * bao(n, len_, tat)


def gio(d, f, q=2.0, tat=3.0, len_=0.005):
    """Tiếng ồn lọc dải, tần số trượt (vút, gió, lửa, nước)."""
    n = int(d * SR)
    x = rng.uniform(-1, 1, n)
    y = np.zeros(n)
    thap = giua = 0.0
    g = 2 * np.sin(np.pi * np.minimum(phong(f, n), SR / 6) / SR)
    for i in range(n):
        thap += g[i] * giua
        cao = x[i] - thap - giua / q
        giua += g[i] * cao
        y[i] = giua
    return y / (np.abs(y).max() + 1e-9) * bao(n, len_, tat)


def keng(d, f, tat=5.0):
    """Tiếng kim loại: nhiều bồi âm không nguyên."""
    y = sum(k * am(d, f * r, tat * (1 + i * 0.4), 0.001) for i, (r, k) in enumerate(((1, 1), (1.47, 0.7), (2.09, 0.5), (2.56, 0.35), (3.9, 0.2))))
    return y / 2.75


def no(d=0.6, f=70, sac=1.0):
    """Cú nổ / cú đập: trầm tụt tần số kèm tiếng vỡ."""
    y = am(d, (f * 2.2, f * 0.55), 4, 0.002, (1, 0.35))
    v = gio(d * 0.7, (2600, 250), 0.8, 5, 0.001)
    y[: len(v)] += v * 0.6 * sac
    return y


def dan(f, d=1.2):
    """Một tiếng gảy đàn (Karplus-Strong)."""
    n, p = int(d * SR), int(SR / f)
    vong = rng.uniform(-1, 1, p)
    y = np.empty(n)
    for i in range(n):
        y[i] = vong[i % p]
        vong[i % p] = 0.497 * (vong[i % p] + vong[(i + 1) % p])
    return y * bao(n, 0.002, 2.5)


def lach_tach(d, so, f=(2500, 6000), dai=0.02):
    """Nhiều tiếng nổ lách tách rải rác (điện, băng, đá vụn, lá)."""
    y = np.zeros(int(d * SR))
    for _ in range(so):
        v = gio(dai * rng.uniform(0.4, 1.5), rng.uniform(*f), 3, 4, 0.001)
        i = int(rng.uniform(0, len(y) - len(v)))
        y[i : i + len(v)] += v * rng.uniform(0.3, 1)
    return y


def tron(*lop):
    """lop = (giây bắt đầu, sóng, độ to)."""
    y = np.zeros(max(int(s * SR) + len(x) for s, x, _ in lop))
    for s, x, k in lop:
        i = int(s * SR)
        y[i : i + len(x)] += x * k
    return y


def ghi(ten, y, to=0.85):
    y = np.tanh(y * 1.2)
    y *= to / (np.abs(y).max() + 1e-9)
    with wave.open(str(RA / f"{ten}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def main():
    RA.mkdir(parents=True, exist_ok=True)
    tu = lambda d=0.45: tron((0, am(d, (220, 660), 0.8, d * 0.7, (1, 0.5, 0.25)), 0.5), (0, gio(d, (300, 1800), 3, 0.5, d * 0.8), 0.35))
    # ── chiêu: đoạn tụ lực rồi cú trúng đúng giây impact ──
    ghi("kim", tron((0.04, keng(0.5, 1400, 6), 0.4), (0.12, keng(0.45, 1750, 6), 0.35), (0.2, keng(0.4, 2100, 6), 0.3),
                    (0.36, gio(0.3, (600, 4200), 2, 1, 0.2), 0.7), (0.62, keng(0.6, 950, 4), 0.9), (0.62, no(0.4, 100, 0.8), 0.6),
                    (0.7, keng(0.45, 1500, 5), 0.7), (0.7, gio(0.18, (5000, 900), 1.5, 3), 0.6)))
    ghi("moc", tron((0.05, lach_tach(0.55, 60, (1800, 4500), 0.035), 0.5), (0.08, gio(0.55, (500, 2200), 2, 0.7, 0.35), 0.7),
                    (0.58, lach_tach(0.3, 25, (600, 1600), 0.05), 0.9), (0.6, no(0.5, 90, 0.5), 0.7), (0.62, am(0.6, (180, 320), 3, 0.05, (1, 0.6, 0.4)), 0.4)))
    ghi("thuy", tron((0.1, am(0.6, (90, 170), 0.8, 0.25, (1, 0.7, 0.5, 0.3)), 0.5), (0.14, gio(0.55, (250, 1100), 4, 0.5, 0.4), 0.8),
                     (0.66, gio(0.7, (3200, 350), 0.9, 3.5, 0.01), 1.0), (0.66, no(0.6, 75, 0.3), 0.8), (0.74, lach_tach(0.5, 35, (900, 2600), 0.03), 0.35)))
    ghi("hoa", tron((0.04, gio(0.6, (200, 900), 1.2, 0.5, 0.45), 0.6), (0.3, gio(0.34, (500, 2400), 1.5, 0.5, 0.25), 0.6),
                    (0.62, no(0.9, 62, 1.2), 1.0), (0.64, gio(0.75, (1400, 200), 0.7, 2.5), 0.7), (0.7, lach_tach(0.6, 45, (1500, 4000), 0.012), 0.35)))
    ghi("tho", tron((0.12, am(0.55, (45, 75), 0.5, 0.4, (1, 0.6, 0.4)), 0.6), (0.46, gio(0.2, (2000, 300), 1.5, 0.5, 0.15), 0.6),
                    (0.66, no(1.0, 48, 0.9), 1.0), (0.66, am(0.5, (130, 40), 3, 0.001, (1, 0.8, 0.6)), 0.8), (0.72, lach_tach(0.55, 55, (300, 1400), 0.035), 0.5)))
    set_ = tron((0, lach_tach(0.09, 30, (2500, 7000), 0.012), 0.9), (0, gio(0.55, (5500, 500), 0.8, 6, 0.001), 1.0), (0.02, no(0.8, 55, 0.6), 0.8))
    ghi("loi", tron((0.05, lach_tach(0.45, 22, (3000, 7000), 0.015), 0.35), (0.05, am(0.5, (110, 130), 0.3, 0.3, (1, 0.8, 0.7, 0.6)), 0.25),
                    (0.42, set_, 0.4), (0.55, set_, 1.0), (0.74, set_, 0.65)))
    gai = [(0.14 + i * 0.047, keng(0.14, 1700 + i * 190, 7), 0.22 + i * 0.03) for i in range(9)]
    ghi("bang", tron(*gai, (0.14, gio(0.5, (900, 4500), 3, 0.5, 0.35), 0.35), (0.6, keng(0.8, 2300, 4), 0.7), (0.6, no(0.45, 95, 0.5), 0.7),
                     (0.62, lach_tach(0.3, 30, (3500, 8000), 0.015), 0.6), (1.25, lach_tach(0.3, 45, (3000, 8000), 0.02), 0.8), (1.25, keng(0.4, 2900, 5), 0.4)))
    ghi("phong", tron((0.14, gio(0.28, (500, 3000), 3, 1, 0.18), 0.7), (0.24, gio(0.28, (700, 3600), 3, 1, 0.18), 0.7),
                      (0.34, gio(0.28, (400, 2600), 3, 1, 0.18), 0.8), (0.52, no(0.25, 130, 0.9), 0.6), (0.52, gio(0.14, (6000, 1500), 2, 3), 0.7),
                      (0.62, gio(0.14, (5000, 1200), 2, 3), 0.6), (0.72, gio(0.18, (6500, 1000), 2, 3), 0.7)))
    ghi("chuong", tron((0.08, tu(0.3), 0.7), (0.32, gio(0.32, (150, 900), 1.5, 0.3, 0.25), 0.9), (0.6, no(0.8, 58, 0.7), 1.0),
                       (0.6, am(0.9, 98, 3, 0.002, (1, 0.6, 0.5, 0.3)), 0.6)))
    mua = [(0.45 + i * 0.022, keng(0.16, float(rng.uniform(1500, 3200)), 8), 0.25) for i in range(26)]
    ghi("van_kiem", tron((0.02, tu(0.6), 0.6), (0.05, keng(1.0, 660, 2), 0.3), *mua, (0.62, am(0.4, (90, 500), 0.4, 0.3, (1, 0.6)), 0.5),
                         (0.8, gio(0.2, (500, 5000), 2, 0.3, 0.18), 0.8), (0.98, no(1.2, 45, 1.3), 1.0), (0.98, keng(1.3, 520, 3), 0.7),
                         (1.0, gio(1.0, (2500, 150), 0.7, 2.5), 0.7)), 0.95)
    # ── giao thủ, né, ngã, mở màn, kết ──
    ghi("chem", tron((0, gio(0.16, (900, 5500), 2.5, 1.5, 0.09), 0.9), (0.09, keng(0.25, 1900, 6), 0.45), (0.09, no(0.18, 140, 0.8), 0.5)), 0.7)
    ghi("ne", gio(0.26, (2600, 500), 4, 1.2, 0.1), 0.55)
    ghi("trung", tron((0, no(0.22, 120, 0.5), 1.0), (0, gio(0.07, 1200, 1, 4, 0.001), 0.6)), 0.7)
    ghi("chi_mang", tron((0, no(0.5, 80, 1.4), 1.0), (0, keng(0.7, 1180, 4), 0.55), (0, am(0.6, (900, 120), 4), 0.3)), 0.95)
    ghi("guc", tron((0, no(0.3, 75, 0.25), 1.0), (0.14, no(0.2, 95, 0.2), 0.45), (0, gio(0.35, (900, 300), 1, 3, 0.02), 0.25)), 0.7)
    cong = tron((0, am(1.6, 104, 3, 0.003, (1, 0.2)), 0.8), (0, keng(1.6, 215, 3), 0.8), (0, gio(0.2, 700, 1, 5), 0.3))
    ghi("bat_dau", cong, 0.75)
    nguNot = (392, 440, 523, 659, 784)  # ngũ cung
    ghi("thang", tron(*[(i * 0.11, dan(f), 0.6) for i, f in enumerate(nguNot)], (0.55, dan(1046, 1.6), 0.7), (0.55, keng(1.4, 1568, 3), 0.15)), 0.8)
    ghi("thua", tron((0, dan(330), 0.8), (0.3, dan(262), 0.8), (0.65, dan(196, 1.6), 0.9), (0.65, am(1.4, 98, 3, 0.05), 0.4)), 0.75)


if __name__ == "__main__":
    main()
