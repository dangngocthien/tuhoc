"""Vẽ biểu tượng pixel cho giao diện (thay emoji và chữ Hán ở thanh tab). Chạy ngoài web: python tao_bieu_tuong.py
Cần pillow. Ghi ảnh vào static/hinh/bt/, mỗi ảnh phóng 2 lần (nearest) để hiển thị đúng cỡ gốc."""
import math
import os

from PIL import Image

RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "hinh", "bt")
PHONG = 2

M = {
    ".": None, "k": (27, 42, 46), "g": (63, 174, 90), "G": (31, 107, 58), "l": (155, 224, 138),
    "y": (230, 185, 58), "Y": (138, 93, 18), "w": (255, 248, 224), "b": (74, 168, 230),
    "B": (43, 95, 166), "r": (200, 69, 45), "p": (138, 98, 200), "n": (122, 74, 36),
    "N": (214, 160, 104), "s": (154, 167, 160), "S": (111, 127, 120), "t": (44, 122, 104),
    "T": (29, 86, 72), "c": (139, 221, 205),
}


def tu_chu(hang, guong=False):
    if guong:
        hang = [h + h[::-1] for h in hang]
    rong = max(len(h) for h in hang)
    hang = [h.ljust(rong, ".") for h in hang]
    anh = Image.new("RGBA", (rong, len(hang)), (0, 0, 0, 0))
    for y, h in enumerate(hang):
        for x, c in enumerate(h):
            if M[c]:
                anh.putpixel((x, y), M[c] + (255,))
    return anh


def vien(anh, mau=M["k"]):
    """Thêm viền 1 điểm ảnh quanh phần đã vẽ."""
    rong, cao = anh.size
    ra = Image.new("RGBA", (rong + 2, cao + 2), (0, 0, 0, 0))
    ra.paste(anh, (1, 1))
    nguon = ra.copy()
    for y in range(ra.height):
        for x in range(ra.width):
            if nguon.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < ra.width and 0 <= b < ra.height and nguon.getpixel((a, b))[3]:
                    ra.putpixel((x, y), mau + (255,))
                    break
    return ra


def luu(ten, anh):
    os.makedirs(RA, exist_ok=True)
    anh.resize((anh.width * PHONG, anh.height * PHONG), Image.NEAREST).save(os.path.join(RA, ten + ".png"))


LA = [
    "..........kkkk..", "........kkllggk.", "......kkllggggGk", "....kkllgggggGGk",
    "...kllgggggggGGk", "..kllggggggGGGk.", "..klgggggGGGGk..", ".kgggggGGGGkk...",
    ".kggGGGGkkk.....", "kkGGGkk.........", "kNkkk...........", "kk..............",
]
GEM = [
    "....kkkk", "...kkwwc", "..kwwcbb", ".kkkkkkk", ".kwcbbbb", "..kwcbbb", "...kwcbb",
    "....kwcb", ".....kwb", "......kk",
]
STAR = [
    ".......k", "......ky", "......ky", ".....kyy", "kkkkkkyy", "kyyyyyyy", ".kyyyyyy",
    "..kyyyyy", "..kyyyyy", ".kyyyyky", ".kyyykk.", ".kkkk...",
]
GLASS = [
    "kkkkkkkk", "kwwwwwww", ".kwwwwww", "..kwwyyy", "...kwyyy", "....kwyy", ".....kyy",
    "......ky", ".......k", "......ky", ".....kyy", "....kyyy", "...kyyyy", "..kyyyyy",
    ".kyyyyyy", "kkkkkkkk",
]
TICK = [
    "..............kk", ".............kgg", "............kggk", "...........kggk.",
    "kk........kggk..", "kggk.....kggk...", ".kggk...kggk....", "..kggk.kggk.....",
    "...kggkggk......", "....kgggk.......", ".....kgk........", "......k.........",
]
CAVE = [
    ".....kkk", "...kkSSS", "..kSSSSS", ".kSSSSSS", ".kSSSkkk", "kSSSSkkk", "kSSSkkkk",
    "kSSSkkkk", "kSSSkkkk", "kSSSkkkk", "kkkkkkkk",
]
BUST = [
    "......kk", ".....kNN", "....kNNN", "....kNNN", ".....kNN", "....kkkk", "..kkttTT",
    ".kttttTT", "kttttttt", "ktttttTT", "kttttttt", "kttttttt", "kkkkkkkk",
]
SPROUT = [
    "........", "...kk..k", "..kllkkg", ".kllggkg", ".kgggGkg", "..kkGkkg", "....kkkg",
    "......kg", "......kg", "...kk.kg", "..knnkkn", ".knnnnnn", ".kkkkkkk",
]
BOOK = [
    ".kkkkkkk", "kwwwwwwn", "kwkkkkkn", "kwwwwwwn", "kwkkkkkn", "kwwwwwwn", "kwkkkkkn",
    "kwwwwwwn", "kkkkkkkk",
]
GEAR = [
    "......kk", "..kk.kSS", ".kSSkSSS", "..kSSSSS", ".kSSSkkk", "kSSSkkww", "kSSSkwww",
    "kSSSkkww", ".kSSSkkk", "..kSSSSS", ".kSSkSSS", "..kk.kSS", "......kk",
]
CHEST = [
    "..kkkkkk", ".kNNNNNN", "kNNNNNNN", "kkkkkkkk", "kNNNNNkY", "kNNNNNkY", "kNNNNNNk",
    "kNNNNNNN", "kkkkkkkk",
]


def kiem():
    a = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for guong in (False, True):
        def d(x, y, c):
            a.putpixel((15 - x if guong else x, y), M[c] + (255,))
        for x in range(5, 14):
            d(x, 15 - x, "w")
            d(x, 16 - x, "s")
        for x, y in ((2, 9), (3, 10), (4, 11), (5, 12), (6, 13)):
            d(x, y, "y")
        for x, y in ((3, 12), (2, 13), (1, 14)):
            d(x, y, "n")
        d(0, 15, "y")
    return vien(a)


def xoay():
    n = 16
    a = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    mau = ["w", "c", "b", "p"]
    for y in range(n):
        for x in range(n):
            dx, dy = x - 7.5, y - 7.5
            d = math.hypot(dx, dy)
            if d > 7.4:
                continue
            ang = math.atan2(dy, dx) / (math.pi / 2)
            a.putpixel((x, y), M[mau[int(d * 0.55 + ang * 1.0) % 4]] + (255,))
    return vien(a)


def lap_lanh():
    a = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
    for y in range(15):
        for x in range(15):
            dx, dy = abs(x - 7), abs(y - 7)
            if dx + dy <= 7 and dx * dy <= 2:
                a.putpixel((x, y), M["w" if dx + dy <= 1 else "y"] + (255,))
    return vien(a)


if __name__ == "__main__":
    luu("la", tu_chu(LA))
    luu("linh_thach", tu_chu(GEM, True))
    luu("sao", tu_chu([h + "." for h in STAR], False) if False else tu_chu([h + h[::-1] + "." for h in STAR]))
    # sao 2, 3, 4 (xanh lá, xanh nước, tím); 5 sao dùng sao.png màu vàng
    for n, mau in ((2, (95, 174, 90)), (3, (77, 155, 209)), (4, (154, 123, 224))):
        sao = tu_chu([h + h[::-1] + "." for h in STAR])
        sao.putdata([mau + (255,) if p[:3] == M["y"] and p[3] else p for p in sao.getdata()])
        luu(f"sao{n}", sao)
    luu("dong_ho", tu_chu(GLASS, True))
    luu("tick", tu_chu(TICK))
    luu("kiem", kiem())
    luu("xoay", xoay())
    luu("lap_lanh", lap_lanh())
    luu("tab_dong_phu", tu_chu(CAVE, True))
    luu("tab_dao_than", tu_chu(BUST, True))
    luu("tab_linh_can", tu_chu(SPROUT, True))
    luu("tab_cong_phap", tu_chu(BOOK, True))
    luu("tab_kho_do", tu_chu(CHEST, True))
    luu("tab_cai_dat", tu_chu(GEAR, True))
    print("xong:", sorted(os.listdir(RA)))
