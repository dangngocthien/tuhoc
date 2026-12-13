// Hình pixel vẽ bằng canvas nhỏ: lá, mây, núi. Phóng nguyên số bằng CSS (image-rendering: pixelated).
// Không cần ảnh ngoài. Dùng bởi chuyen_canh.js (lá), may.js (mây) và đầu trang tu tiên (núi).
(() => {
  const PX = (window.PX = { DON_VI: 3, LA_W: 18, MAY_W: 40, MAY_H: 16 });

  const tao = (rong, cao) => {
    const cv = document.createElement("canvas");
    cv.width = rong;
    cv.height = cao;
    return cv;
  };
  const diem = (ctx, x, y, mau) => {
    ctx.fillStyle = mau;
    ctx.fillRect(x, y, 1, 1);
  };
  // Viền 1 điểm quanh mọi ô đã tô (lưới lo[x][y] = true là có màu).
  const vienQuanh = (ctx, lo, rong, cao, mau) => {
    for (let x = 0; x < rong; x++) {
      for (let y = 0; y < cao; y++) {
        if (lo[x][y]) continue;
        if ((x > 0 && lo[x - 1][y]) || (x < rong - 1 && lo[x + 1][y]) || (y > 0 && lo[x][y - 1]) || (y < cao - 1 && lo[x][y + 1])) diem(ctx, x, y, mau);
      }
    }
  };

  // Lá: [màu sáng, màu tối]
  const MAU_LA = [["#9be08a", "#3fae5a"], ["#8fd49a", "#2f8f4a"], ["#b6e58a", "#5cc27a"], ["#a5d98a", "#4aa564"], ["#e0ec8a", "#b8c94a"], ["#f2f0b8", "#d9e5a0"], ["#f3dc8a", "#e3c25a"]];
  const khoLa = {};
  PX.soMauLa = MAU_LA.length;
  // dang 0: lá thon (cao 7), dang 1: lá bản rộng (cao 9). Trả về { src, w, h } theo điểm ảnh gốc.
  PX.la = (mau, dang) => {
    const khoa = mau + "_" + dang;
    if (khoa in khoLa) return khoLa[khoa];
    const W = PX.LA_W;
    const H = dang ? 9 : 7;
    const rong = W + 2;
    const cao = H + 2;
    const cv = tao(rong, cao);
    const ctx = cv.getContext("2d");
    const lo = Array.from({ length: rong }, () => Array(cao).fill(false));
    const giua = (H - 1) / 2 + 1;
    for (let x = 0; x < W; x++) {
      const t = (x + 0.5) / W;
      const nua = Math.round(((H - 1) / 2) * Math.sin(Math.PI * Math.pow(t, 0.75)));
      for (let y = giua - nua; y <= giua + nua; y++) {
        lo[x + 1][y] = true;
        diem(ctx, x + 1, y, y < giua ? MAU_LA[mau][0] : y > giua ? MAU_LA[mau][1] : "#1d5c34");
      }
    }
    vienQuanh(ctx, lo, rong, cao, "#1b2a2e");
    return (khoLa[khoa] = { src: cv.toDataURL(), w: rong, h: cao });
  };

  // Mây: gộp vài vòng tròn, chỉ tô điểm ảnh cứng, đáy phẳng, viền xanh nhạt.
  const khoMay = {};
  PX.may = (bien) => {
    if (bien in khoMay) return khoMay[bien];
    const W = PX.MAY_W;
    const H = PX.MAY_H;
    let hat = 7 + bien * 13;
    const ngau = () => ((hat = (hat * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
    const day = H - 3;
    const vong = [];
    for (let cx = 7 + ngau() * 3; cx < W - 6; cx += 6 + ngau() * 6) {
      const r = 3 + ngau() * 4;
      vong.push([cx, day - r + 1 - ngau() * 2, r]);
    }
    const cv = tao(W, H);
    const ctx = cv.getContext("2d");
    const lo = Array.from({ length: W }, () => Array(H).fill(false));
    const trong = (x, y) => y <= day && vong.some(([cx, cy, r]) => Math.hypot(x - cx, y - cy) <= r);
    for (let x = 0; x < W; x++) {
      for (let y = 0; y < H; y++) {
        const co = trong(x, y) || (y >= day - 2 && y <= day && x > vong[0][0] - 2 && x < vong[vong.length - 1][0] + 2);
        if (!co) continue;
        lo[x][y] = true;
        diem(ctx, x, y, y >= day - 1 ? "#d5e8df" : "#ffffff");
      }
    }
    vienQuanh(ctx, lo, W, H, "#9fc2b5");
    return (khoMay[bien] = { src: cv.toDataURL(), w: W, h: H });
  };

  // Núi: ba lớp sườn nhọn, vẽ theo lưới điểm ảnh của màn hình (mỗi điểm = DON_VI px).
  const tam = (t) => Math.abs((((t % 1) + 1) % 1) * 2 - 1);
  PX.nui = (cv) => {
    const w = Math.ceil(innerWidth / PX.DON_VI);
    const h = 16;
    cv.width = w;
    cv.height = h;
    const ctx = cv.getContext("2d");
    const lop = [["#b7d3c3", "#c6ddcf", 12, 52, 31, 0.3], ["#9fc4b2", "#b0d0c0", 9, 34, 11, 0.55], ["#6fa592", "#86b8a6", 5, 24, 5, 0.8]];
    for (const [mau, sang, bien, chuKy, lech, phu] of lop) {
      for (let x = 0; x < w; x++) {
        const cao = Math.round(3 + bien * (0.65 * (1 - tam((x + lech) / chuKy)) + 0.35 * (1 - tam((x * 1.7 + lech * 3) / (chuKy * 0.6)))) * (0.6 + phu * 0.5));
        const y0 = Math.max(0, h - cao);
        for (let y = y0; y < h; y++) diem(ctx, x, y, y === y0 ? sang : mau);
      }
    }
  };

  document.addEventListener("DOMContentLoaded", () => {
    const cv = document.querySelector(".top canvas.nui");
    if (!cv) return;
    PX.nui(cv);
    let hen = 0;
    addEventListener("resize", () => { clearTimeout(hen); hen = setTimeout(() => PX.nui(cv), 150); });
  });
})();
