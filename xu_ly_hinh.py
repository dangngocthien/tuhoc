"""Xử lý ảnh Gemini trước khi bỏ vào static/hinh/. Công cụ ngoài, web không cần (cần: pillow, numpy, opencv-python-headless).

  python xu_ly_hinh.py nen vao.png ra.webp                     nền: xóa dấu sao Gemini, lưu webp
  python xu_ly_hinh.py nhan_vat vao.png ra.png [--cao 400]     nhân vật nền magenta: xóa dấu sao, tách nền, cắt sát, đổi chiều cao
  python xu_ly_hinh.py luoi vao.png thu_muc ten1,ten2,... [--cot 5] [--canh 96]
                                                               bảng biểu tượng nền magenta: cắt từng ô thành ten1.png, ten2.png...
  python xu_ly_hinh.py khung v1.png,v2.png,... thu_muc ten1,ten2,...
                       bảng 6 khung đấu (3 cột x 2 hàng, nền magenta): mỗi ảnh ra một dải ngang 6 khung cùng cỡ,
                       chân nằm giữa đáy ô. Khung: thủ thế, lấy đà, đánh, thu chiêu, trúng đòn, gục.
                       Đưa nhiều ảnh cùng lúc thì xóa dấu sao sạch hơn.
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


def bo_sao_chong(ds):
    """Dấu sao là lớp trắng mờ cố định: đo độ mờ ở chỗ nền magenta của mọi ảnh (cùng cỡ) rồi trừ ngược ra."""
    h, w = ds[0].shape[:2]
    y0, y1, x0, x1 = h - 154, h - 82, w - 160, w - 88
    do_mo = np.zeros((y1 - y0, x1 - x0))
    for a in ds:
        o = a[y0:y1, x0:x1].astype(float)
        nen = (o[..., 0] > 240) & (o[..., 2] > 240) & (o[..., 1] < 200)
        do_mo = np.maximum(do_mo, np.where(nen & (o[..., 1] > 12), o[..., 1] / 255, 0))
    do_mo = cv2.morphologyEx(do_mo.astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))[..., None]
    for a in ds:
        o = a[y0:y1, x0:x1].astype(float)
        a[y0:y1, x0:x1] = np.clip((o - do_mo * 255) / (1 - do_mo), 0, 255).astype(np.uint8)
    return ds


def dai_khung(anh, cao=160):
    """Cắt bảng 3x2 theo từng mảng liền (vũ khí được phép lấn ô), trả về dải ngang 6 khung cùng cỡ."""
    rgba = np.array(tach_magenta(anh))
    so, nhan, tk, tam = cv2.connectedComponentsWithStats((rgba[..., 3] > 0).astype(np.uint8))
    o_cao, o_rong = anh.shape[0] / 2, anh.shape[1] / 3
    khung = []
    for k in range(6):
        hang, cot = divmod(k, 3)
        ds = [i for i in range(1, so) if tk[i, cv2.CC_STAT_AREA] > 40
              and int(tam[i][0] // o_rong) == cot and int(tam[i][1] // o_cao) == hang]
        m = np.isin(nhan, ds)
        ys, xs = np.nonzero(m)
        o = rgba.copy()
        o[~m] = 0
        o = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        chan = np.nonzero(o[-22:, :, 3])[1]
        truc = o.shape[1] / 2 if k == 5 else (chan.min() + chan.max()) / 2
        khung.append((o, truc))
    ti = cao / khung[0][0].shape[0]
    nho = []
    for o, truc in khung:
        pm = o.astype(np.float32)
        pm[..., :3] *= pm[..., 3:] / 255
        pm = cv2.resize(pm, (round(o.shape[1] * ti), round(o.shape[0] * ti)), interpolation=cv2.INTER_AREA)
        duc = pm[..., 3] >= 128
        rgb = np.clip(pm[..., :3] * 255 / np.maximum(pm[..., 3:], 1), 0, 255)
        nho.append((np.dstack([rgb * duc[..., None], duc * 255]).astype(np.uint8), round(truc * ti)))
    nua = max(max(t, o.shape[1] - t) for o, t in nho) + 2
    ch = max(o.shape[0] for o, _ in nho) + 2
    ra = np.zeros((ch, nua * 12, 4), np.uint8)
    for k, (o, t) in enumerate(nho):
        x = k * nua * 2 + nua - t
        ra[ch - o.shape[0]:ch, x:x + o.shape[1]] = o
    return Image.fromarray(ra, "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=("nen", "nhan_vat", "luoi", "khung"))
    ap.add_argument("vao")
    ap.add_argument("ra")
    ap.add_argument("ten", nargs="?", default="")
    ap.add_argument("--cao", type=int, default=400)
    ap.add_argument("--cot", type=int, default=5)
    ap.add_argument("--canh", type=int, default=96)
    a = ap.parse_args()
    if a.lenh == "khung":
        ds = bo_sao_chong([np.array(Image.open(f).convert("RGB")) for f in a.vao.split(",")])
        Path(a.ra).mkdir(parents=True, exist_ok=True)
        for anh, t in zip(ds, a.ten.split(",")):
            dai_khung(anh).save(Path(a.ra) / f"{t}.png", optimize=True)
        return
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
