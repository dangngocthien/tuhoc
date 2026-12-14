// Cảnh Kho Đồ vẽ pixel bằng canvas: nhân vật ngồi thiền, pháp bảo và phù lơ lửng, vòng trận pháp dưới chân.
// Món mới đeo bay từ dưới lên vị trí; món vừa tháo bay xuống mờ dần.
(() => {
  const cv = document.querySelector("canvas.kd-pixel:not([data-chay])");
  if (!cv) return;
  cv.dataset.chay = "1";
  const g = cv.getContext("2d");
  const W = cv.width, H = cv.height, CX = W / 2, CY = 106, V = "#18282b";
  const MAU_HE = { "Kim": "#e8d27a", "Mộc": "#5fae5a", "Thủy": "#4d9bd1", "Hỏa": "#d9643a", "Thổ": "#b98b2e",
    "Phong": "#6fd0b4", "Lôi": "#9a7be0", "Băng": "#8fd4ee" };
  const PHAM = ["Phàm", "Hoàng", "Huyền", "Địa"];
  const MAU_PHAM = ["#cdd3c2", "#e8d27a", "#9a7be0", "#f0c04a"];
  const mau = MAU_HE[cv.dataset.he] || "#6fd0b4";
  const mauTran = MAU_HE[cv.dataset.tranHe] || mau;
  const coTran = cv.dataset.tran === "1";
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const deo = JSON.parse(cv.dataset.deo || "[]");
  const bd = performance.now();

  // So với lần vẽ trước (còn nhớ trên window, sống qua các lần HTMX đổi trang) để biết món nào mới đeo, món nào vừa tháo.
  const truoc = window.khoDoTruoc;
  window.khoDoTruoc = deo;
  const maTruoc = (truoc || []).map((d) => d.ma), maNay = deo.map((d) => d.ma);

  const VI_TRI = { phap_bao: [[CX - 52, CY - 34], [CX + 52, CY - 34]], phu: [[CX, CY - 64]] };
  const dem = { phap_bao: 0, phu: 0 };
  const xep = (d, t0) => {
    const ds = VI_TRI[d.kieu];
    const [tx, ty] = ds[Math.min(dem[d.kieu]++, ds.length - 1)];
    return { d, tx, ty, ph: tx * 0.1, t0 };
  };
  const dang = deo.map((d) => xep(d, truoc && !maTruoc.includes(d.ma) && !itDong ? bd : -1e9));
  let roi = itDong || !truoc ? [] : truoc.filter((d) => !maNay.includes(d.ma))
    .map((d) => ({ ...xep(d, bd), t0: bd }));

  const o = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
  const bau = (cx, cy, rx, ry, c) => {
    for (let dy = -ry; dy <= ry; dy++) {
      const dx = Math.round(rx * Math.sqrt(1 - (dy * dy) / (ry * ry + ry)));
      o(cx - dx, cy + dy, dx * 2, 1, c);
    }
  };
  const vong = (rx, ry, so, pha, c, co = 1) => {
    for (let i = 0; i < so; i++) {
      const a = (i / so) * Math.PI * 2 + pha;
      o(CX + Math.cos(a) * rx, CY + Math.sin(a) * ry, co, co, c);
    }
  };
  const nui = (dinh, chan, c, tuyet) => {
    for (const [x, y, rong] of dinh) {
      for (let h = 0; h < chan - y; h++) {
        const nua = Math.round((h * rong) / (chan - y)) + 2 + ((h * 7) % 3);
        o(x - nua, y + h, nua * 2, 1, c);
        if (tuyet && h < 7) o(x - nua, y + h, nua * 2 - (h % 3), 1, tuyet);
      }
    }
  };
  const may = (x, y) => {
    o(x + 6, y, 14, 3, "#f4efd8"); o(x, y + 3, 28, 4, "#f4efd8"); o(x + 4, y + 7, 20, 2, "#dfe8d4");
  };
  const nhanVat = (nhac) => {
    const y = CY - 34 + nhac, ao = "#2c7a68", aoT = "#1f5c4e", da = "#e8b98c", toc = "#2b2320";
    o(CX - 17, y + 27, 34, 8, V); o(CX - 16, y + 28, 32, 6, aoT); o(CX - 5, y + 30, 10, 3, ao);
    o(CX - 10, y + 14, 20, 15, V); o(CX - 9, y + 15, 18, 13, ao);
    o(CX - 14, y + 18, 5, 11, V); o(CX - 13, y + 19, 4, 9, aoT);
    o(CX + 9, y + 18, 5, 11, V); o(CX + 9, y + 19, 4, 9, aoT);
    for (let i = 0; i < 5; i++) { o(CX - 5 + i, y + 15 + i, 2, 1, "#f4efd8"); o(CX + 3 - i, y + 15 + i, 2, 1, "#f4efd8"); }
    o(CX - 9, y + 24, 18, 2, "#b98b2e");
    o(CX - 4, y + 26, 8, 4, V); o(CX - 3, y + 27, 6, 2, da);
    o(CX - 8, y + 1, 16, 14, V); o(CX - 7, y + 2, 14, 12, da);
    o(CX - 7, y + 2, 14, 4, toc); o(CX - 7, y + 6, 2, 5, toc); o(CX + 5, y + 6, 2, 5, toc);
    o(CX - 4, y - 4, 8, 6, V); o(CX - 3, y - 3, 6, 5, toc); o(CX - 5, y, 10, 1, "#b98b2e");
    o(CX - 4, y + 9, 3, 1, V); o(CX + 1, y + 9, 3, 1, V); o(CX - 1, y + 12, 2, 1, "#a8684a");
  };

  // Hình pháp bảo: suy ra từ chữ cuối của tên. c = màu hệ, p = màu phẩm.
  const HINH_TU = { "Kiếm": "kiem", "Đao": "kiem", "Kích": "kiem", "Liêm": "kiem", "Trượng": "kiem", "Chùy": "kiem",
    "Châm": "kiem", "Trâm": "kiem", "Châu": "chau", "Tâm": "chau", "Hoàn": "chau", "Luân": "chau", "Bội": "chau",
    "Ấn": "an", "Đỉnh": "an", "Thuẫn": "an", "Giáp": "an", "Ngoa": "an", "Kính": "kinh",
    "Phiên": "phien", "Phiến": "phien", "Đăng": "dang" };
  const HINH = {
    kiem: (x, y, c, p) => {
      y -= 3;
      o(x - 3, y - 12, 6, 20, V); o(x - 2, y - 14, 4, 3, V); o(x - 1, y - 16, 2, 2, V); o(x, y - 17, 1, 1, V);
      o(x - 2, y - 11, 2, 18, "#f4f8f2"); o(x, y - 11, 1, 18, c); o(x + 1, y - 11, 1, 18, "#9fb0ab");
      o(x - 2, y - 13, 2, 2, "#f4f8f2"); o(x - 1, y - 15, 1, 1, "#f4f8f2"); o(x, y - 14, 2, 3, "#c9d6d1");
      o(x - 7, y + 7, 14, 4, V); o(x - 6, y + 8, 12, 2, "#d9a93a"); o(x - 6, y + 8, 12, 1, "#f6dc7a");
      o(x - 1, y + 7, 3, 4, V); o(x - 1, y + 8, 2, 2, p); o(x - 1, y + 8, 1, 1, "#fff");
      o(x - 2, y + 11, 4, 8, V);
      for (let k = 0; k < 3; k++) { o(x - 1, y + 12 + k * 2, 2, 1, "#7a4a22"); o(x - 1, y + 13 + k * 2, 2, 1, "#a8683a"); }
      o(x - 3, y + 19, 6, 4, V); o(x - 2, y + 20, 4, 2, "#d9a93a"); o(x - 2, y + 20, 1, 1, "#f6dc7a");
    },
    chau: (x, y, c, p) => {
      bau(x, y, 7, 7, V); bau(x, y, 6, 6, c); o(x - 4, y - 4, 3, 2, "#fff"); o(x - 5, y - 3, 1, 2, "#fff"); o(x + 2, y + 2, 2, 2, p);
    },
    an: (x, y, c, p) => {
      o(x - 4, y - 8, 9, 6, V); o(x - 3, y - 7, 7, 4, c); o(x - 2, y - 6, 5, 1, p);
      o(x - 8, y - 3, 17, 11, V); o(x - 7, y - 2, 15, 9, c); o(x - 7, y - 2, 15, 2, p); o(x - 4, y + 3, 9, 1, V);
    },
    kinh: (x, y, c, p) => {
      o(x - 1, y + 8, 3, 6, V); o(x, y + 8, 1, 5, p);
      bau(x, y, 8, 8, V); bau(x, y, 7, 7, p); bau(x, y, 5, 5, "#cfe8ee");
      o(x - 3, y - 3, 3, 1, "#fff"); o(x - 2, y - 2, 3, 1, "#fff"); bau(x + 2, y + 2, 2, 2, c);
    },
    phien: (x, y, c, p, t) => {
      o(x - 7, y - 14, 3, 28, V); o(x - 6, y - 13, 1, 26, "#8a6516");
      const w = Math.floor(t * 3) % 2;
      o(x - 4, y - 12, 13 + w, 12, V); o(x - 3, y - 11, 11 + w, 10, c); o(x - 3, y - 8, 11 + w, 2, p);
    },
    dang: (x, y, c, p) => {
      o(x - 1, y - 13, 3, 4, V); o(x - 5, y - 9, 11, 3, V); o(x - 4, y - 8, 9, 1, p);
      o(x - 6, y - 6, 13, 13, V); o(x - 5, y - 5, 11, 11, c);
      g.globalAlpha = 0.8; o(x - 3, y - 3, 7, 7, "#fff6c8"); g.globalAlpha = 1;
      o(x - 5, y + 7, 11, 2, V); o(x, y + 9, 1, 5, p);
    },
    phu: (x, y, c, p) => {
      o(x - 6, y - 9, 13, 19, V); o(x - 5, y - 8, 11, 17, "#f4efd8"); o(x - 5, y - 8, 11, 2, p);
      const m = "#b3402a";
      o(x - 3, y - 4, 7, 1, m); o(x, y - 5, 1, 8, m); o(x - 3, y, 3, 1, m); o(x + 1, y + 2, 3, 1, m); o(x - 2, y + 4, 5, 1, m);
      o(x - 5, y + 7, 11, 1, c);
    },
  };
  const hinhCua = (d) => d.kieu === "phu" ? "phu" : HINH_TU[d.ten.split(" ").pop().normalize("NFC")] || "chau";

  const veMon = (it, x, y, t, ms) => {
    const d = it.d, i = Math.max(0, PHAM.indexOf(d.pham));
    const c = MAU_HE[d.he] || (d.kieu === "phu" ? MAU_PHAM[i] : mau), p = MAU_PHAM[i];
    HINH[hinhCua(d)](Math.round(x), Math.round(y), c, p, t);
  };

  // --- Hiệu ứng pixelfx (cùng cách với Động Phủ): nạp bất đồng bộ, cảnh vẫn vẽ trong lúc chờ. ---
  let lop = null;  // { tien(dt), ve(tenLop) }
  const dai = (hex) => {  // dải 8 màu từ tối tới sáng quanh màu gốc
    const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    return [-0.82, -0.72, -0.62, -0.5, -0.38, -0.24, 0, 0.7].map((k) =>
      "#" + c.map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k).toString(16).padStart(2, "0")).join(""));
  };
  const napHieuUng = async () => {
    const goc = "/static/pixelfx/";
    const [core, vongPhu, dp, rieng, kiem, ngoc, phu] = await Promise.all(["core/index.js", "fx/arcane/rune-circle.js",
      "fx/dong_phu/hieu-ung.js", "fx/kho_do/hieu-ung.js", "fx/kho_do/kiem.js", "fx/kho_do/ngoc.js", "fx/kho_do/phu.js"].map((f) => import(goc + f)));
    const { createFrame, clearFrame, createFx, composite } = core;
    const frame = createFrame(W, H), dem = document.createElement("canvas");
    dem.width = W; dem.height = H;
    const d = dem.getContext("2d"), anh = d.createImageData(W, H);
    const tao = (mod, x, y, hex, them) => createFx(mod, { x, y, palette: dai(hex).map(core.hex), ...them });
    const ds = [tao(vongPhu, CX, CY, mauTran, { light: 0.6 })];
    if (coTran) ds.push(tao(dp.tranNgoai, CX, CY, "#f0b429"));
    ds.push(tao(dp.tuKhi, CX, CY - 12, mau));
    const hen = [];  // hiệu ứng chờ tới giờ: [sau bao giây, tạo]
    for (const it of dang) {
      const i = Math.max(0, PHAM.indexOf(it.d.pham));
      const c = MAU_HE[it.d.he] || (it.d.kieu === "phu" ? MAU_PHAM[i] : mau);
      const mod = { kiem, chau: ngoc, phu }[hinhCua(it.d)];
      if (mod) {  // kiếm, ngọc, phù: pixelfx vẽ trọn (thân, hào quang), bay theo vị trí món
        it.fx = tao(mod, it.tx, it.ty, c, mod === kiem ? { tilt: it.tx < CX ? -0.38 : 0.38 } : {});
        ds.push(it.fx);
        if (it.t0 > -1e8) hen.push([0.8, () => tao(rieng.bayToi, it.tx, it.ty, c)]);
        continue;
      }
      const hao = () => tao(rieng.haoQuang, it.tx, it.ty, c, { n: i, seed: 5 + it.tx });
      if (it.t0 > -1e8) {  // món mới đeo: tới nơi (0,8 giây) mới có hào quang và vòng nở
        hen.push([0.8, hao], [0.8, () => tao(rieng.bayToi, it.tx, it.ty, c)]);
      } else ds.push(hao());
    }
    let gio = 0;
    lop = {
      tien(dt) {
        gio += dt;
        for (let i = hen.length - 1; i >= 0; i--) if (gio >= hen[i][0]) ds.push(hen.splice(i, 1)[0][1]());
        for (let i = ds.length - 1; i >= 0; i--) { ds[i].update(dt); if (ds[i].done()) ds.splice(i, 1); }
      },
      ve(ten) {
        clearFrame(frame);
        for (const fx of ds) fx.draw(frame, ten);
        composite(frame, anh.data, null);
        d.putImageData(anh, 0, 0);
        g.drawImage(dem, 0, 0);
      },
    };
    if (itDong) { lop.tien(1); ve(0); }
  };

  const ve = (ms) => {
    const t = itDong ? 0 : ms / 1000;
    g.clearRect(0, 0, W, H);
    bau(W - 34, 24, 10, 10, "#f0dc9a");
    nui([[32, 40, 30], [78, 58, 26], [W - 62, 34, 34], [W - 22, 62, 24]], 108, "#a9cbb8", "#f4efd8");
    nui([[14, 66, 24], [52, 82, 22], [W - 40, 74, 28]], 116, "#72a893");
    for (let y = 92; y < 116; y++) {
      const buoc = y < 100 ? 4 : y < 108 ? 2 : 1;
      for (let x = (y * 2) % buoc; x < W; x += buoc) g.clearRect(x, y, 1, 1);
    }
    may(((t * 3 + 20) % (W + 40)) - 30, 30);
    may(((t * 2 + 130) % (W + 40)) - 30, 56);
    bau(CX, CY + 14, 80, 20, V); bau(CX, CY + 10, 80, 20, "#5f716c");
    bau(CX, CY + 2, 80, 22, V); bau(CX, CY + 1, 78, 20, "#b9c2b4"); bau(CX, CY, 72, 17, "#cdd3c2");
    lop?.ve("back");
    for (const it of dang) if (ms - it.t0 >= 800) {  // bóng món lơ lửng trên bệ đá: cao thì bóng nhỏ và nhạt
      const cao = Math.sin(t * 1.8 + it.ph);
      g.globalAlpha = 0.28; bau(it.tx, CY + 4, 9 - Math.round(cao), 2, V); g.globalAlpha = 1;
    }
    const nhac = Math.round(Math.sin(t * 1.6));
    g.globalAlpha = 0.22 + 0.08 * Math.sin(t * 1.6);
    bau(CX, CY - 20, 26, 28, mau);
    g.globalAlpha = 1;
    bau(CX, CY + 2, 20, 4, "#9aa897");
    nhanVat(nhac);
    for (const it of dang) if (it.fx) {  // kiếm, ngọc, phù pixelfx: bay từ dưới lên rồi tự lơ lửng
      const bay = Math.min(1, (ms - it.t0) / 800), e = 1 - (1 - bay) ** 3;
      it.fx.options.x = CX + (it.tx - CX) * e; it.fx.options.y = CY + 14 + (it.ty - CY - 14) * e;
    }
    lop?.ve("front");

    // pháp bảo, phù: bay vào lúc mới đeo rồi lơ lửng nhấp nhô; tới nơi thì bung một vòng linh khí
    for (const it of dang) {
      const bay = Math.min(1, (ms - it.t0) / 800), e = 1 - (1 - bay) ** 3;
      const x = CX + (it.tx - CX) * e, y = CY + 14 + (it.ty - CY - 14) * e;
      const troi = bay >= 1 ? Math.sin(t * 1.8 + it.ph) * 2.5 : 0;
      if (bay < 1) for (let k = 1; k <= 5; k++) {
        const ek = 1 - (1 - Math.max(0, bay - k * 0.05)) ** 3;
        o(CX + (it.tx - CX) * ek + (k % 2 ? 3 : -3), CY + 14 + (it.ty - CY - 14) * ek, 2, 2, k % 2 ? "#f0c04a" : mau);
      }
      if (!it.fx) veMon(it, x, y + troi, t, ms);
    }
    // món vừa tháo: bay xuống và mờ dần
    roi = roi.filter((it) => ms - it.t0 < 500);
    for (const it of roi) {
      const p = (ms - it.t0) / 500;
      g.globalAlpha = 1 - p;
      veMon(it, it.tx + (CX - it.tx) * p, it.ty + (CY + 14 - it.ty) * p, t, ms);
      g.globalAlpha = 1;
    }
  };

  napHieuUng().catch((e) => console.warn("pixelfx:", e));
  if (itDong) { ve(0); return; }
  let cuoi = 0;
  const chay = (ms) => {
    if (!cv.isConnected) return;
    if (ms - cuoi > 45) { lop?.tien(cuoi ? Math.min(0.1, (ms - cuoi) / 1000) : 0); ve(ms); cuoi = ms; }
    requestAnimationFrame(chay);
  };
  ve(bd);
  requestAnimationFrame(chay);
})();
