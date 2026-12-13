"""Xử lý ảnh Gemini trước khi bỏ vào static/hinh/. Công cụ ngoài, web không cần (cần: pillow, numpy, opencv-python-headless).

  python xu_ly_hinh.py nen vao.png ra.webp                     nền: xóa dấu sao Gemini, lưu webp
  python xu_ly_hinh.py nhan_vat vao.png ra.png [--cao 400]     nhân vật nền magenta: xóa dấu sao, tách nền, cắt sát, đổi chiều cao
  python xu_ly_hinh.py luoi vao.png thu_muc ten1,ten2,... [--cot 5] [--canh 96]
                                                               bảng biểu tượng nền magenta: cắt từng ô thành ten1.png, ten2.png...
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def bo_dau_sao(a):
    """Dấu sao Gemini luôn nằm gần góc phải dưới (cách mép khoảng 124 và 118 px); tô lại bằng inpaint."""
    h, w = a.shape[:2]
    cx, cy, r = w - 124, h - 118, 36
    y0, y1, x0, x1 = max(0, cy - r), min(h, cy + r), max(0, cx - r), min(w, cx + r)
    sang = a.astype(int).mean(axis=2)
    nen = np.median(np.concatenate([sang[y0:y1, x0:x0 + 6].ravel(), sang[y0:y1, x1 - 6:x1].ravel()]))
    mask = np.zeros((h, w), np.uint8)
    mask[y0:y1, x0:x1] = (sang[y0:y1, x0:x1] > nen + 25) * 255
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    return cv2.inpaint(a, mask, 4, cv2.INPAINT_TELEA)


def tach_magenta(a):
    """RGBA: magenta thành trong suốt, viền còn hồng thì kéo về màu thân."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    m = np.minimum(r, b) - g
    out = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    out[..., 3] = np.where(m > 70, 0, 255)
    for i in (0, 2):  # khử viền hồng
        out[..., i] = np.where((m > 25) & (m <= 70), np.minimum(a[..., i], g + 25), out[..., i])
    return Image.fromarray(out, "RGBA")


def cat_sat(im, le=4):
    x0, y0, x1, y1 = im.getchannel("A").getbbox()
    return im.crop((max(0, x0 - le), max(0, y0 - le), min(im.width, x1 + le), min(im.height, y1 + le)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=("nen", "nhan_vat", "luoi"))
    ap.add_argument("vao")
    ap.add_argument("ra")
    ap.add_argument("ten", nargs="?", default="")
    ap.add_argument("--cao", type=int, default=400)
    ap.add_argument("--cot", type=int, default=5)
    ap.add_argument("--canh", type=int, default=96)
    a = ap.parse_args()
    anh = bo_dau_sao(np.array(Image.open(a.vao).convert("RGB")))
    if a.lenh == "nen":
        Image.fromarray(anh).save(a.ra, quality=85)
    elif a.lenh == "nhan_vat":
        im = cat_sat(tach_magenta(anh))
        im.resize((round(im.width * a.cao / im.height), a.cao), Image.LANCZOS).save(a.ra)
    else:
        ten = a.ten.split(",")
        hang = -(-len(ten) // a.cot)
        h, w = anh.shape[0] // hang, anh.shape[1] // a.cot
        Path(a.ra).mkdir(parents=True, exist_ok=True)
        for k, t in enumerate(ten):
            y, x = divmod(k, a.cot)
            im = cat_sat(tach_magenta(anh[y * h:(y + 1) * h, x * w:(x + 1) * w]), 2)
            canh = max(im.size)
            o = Image.new("RGBA", (canh, canh))
            o.paste(im, ((canh - im.width) // 2, (canh - im.height) // 2))
            o.resize((a.canh, a.canh), Image.LANCZOS).save(Path(a.ra) / f"{t}.png")


if __name__ == "__main__":
    main()
