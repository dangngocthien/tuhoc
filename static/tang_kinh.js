// Tàng Kinh Các: vật trên 8 bệ (vẽ theo phẩm), hiệu ứng từng tầng, thẻ công pháp và lật trang.
(() => {
  const cv = document.querySelector("canvas.tk-pixel:not([data-chay])");
  if (!cv) return;
  cv.dataset.chay = "1";
  const goc = cv.closest(".canh"), popup = document.getElementById("tk-popup");
  const g = cv.getContext("2d"), W = cv.width, H = cv.height, V = "#1c1712";
  const tang = +cv.dataset.tang, mo = cv.dataset.mo === "1";
  const he = JSON.parse(cv.dataset.mon || "[]");
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const MAU_HE = { "Kim": "#e8d27a", "Mộc": "#5fae5a", "Thủy": "#4d9bd1", "Hỏa": "#d9643a", "Thổ": "#b98b2e",
    "Phong": "#6fd0b4", "Lôi": "#9a7be0", "Băng": "#8fd4ee" };
  const MAU_TANG = ["#cdd3c2", "#f0c04a", "#6fd8d0", "#ffd66b"][tang - 1];
  // tâm mặt bệ (tọa độ canvas = tọa độ ảnh / 3), cùng thứ tự với .tk-b1 .. .tk-b8
  const BE = [[139, 164], [195, 164], [253, 164], [309, 164], [108, 201], [184, 201], [264, 201], [339, 201]];
  const DEN = [[[100, 44], [170, 73], [278, 73], [350, 44]], [[100, 44], [138, 36], [170, 73], [278, 73], [309, 36], [349, 44]],
    [[100, 44], [138, 36], [170, 73], [278, 73], [309, 36], [349, 44]], [[100, 44], [138, 36], [170, 73], [278, 73], [309, 36], [349, 44]]][tang - 1];
  let trang = 0;

  // --- thẻ công pháp và lật trang ---
  const the = () => popup.querySelectorAll("[data-tk-ct]");
  const dong = () => { the().forEach((e) => { e.hidden = true; }); popup.hidden = true; };
  goc.querySelectorAll("[data-tk-i]").forEach((b) => b.addEventListener("click", () => {
    dong(); popup.querySelector(`[data-tk-ct="${b.dataset.tkI}"]`).hidden = false; popup.hidden = false;
  }));
  popup.addEventListener("click", (e) => { if (e.target === popup || e.target.closest("[data-tk-dong]")) dong(); });
  if (!window.tkPhim) {
    window.tkPhim = true;
    document.addEventListener("keydown", (e) => {
      const p = document.getElementById("tk-popup");
      if (e.key === "Escape" && p && !p.hidden) { p.querySelectorAll("[data-tk-ct]").forEach((x) => { x.hidden = true; }); p.hidden = true; }
    });
  }
  goc.querySelectorAll("[data-tk-trang]").forEach((b) => b.addEventListener("click", () => {
    const nhan = goc.querySelector("[data-tk-so]"), tong = +nhan.dataset.tong;
    trang = (trang + +b.dataset.tkTrang + tong) % tong;
    nhan.textContent = `${trang + 1}/${tong}`;
    goc.querySelectorAll("[data-tk-i]").forEach((x) => { x.hidden = Math.floor(+x.dataset.tkI / 8) !== trang; });
    if (itDong) ve(0);
  }));

  // --- vật trên bệ: mỗi phẩm một hình, dây buộc / lõi theo màu hệ ---
  const o = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
  const VAT = [
    (x, y, c) => {  // Phàm: sách đóng chỉ
      o(x - 8, y - 11, 17, 21, V); o(x - 7, y - 10, 15, 19, "#4f6d8c"); o(x + 6, y - 9, 2, 18, "#e8dfc4");
      for (let k = 0; k < 5; k++) o(x - 7, y - 8 + k * 4, 3, 1, "#e8dfc4");
      o(x - 1, y - 8, 5, 13, "#efe6c8"); o(x + 1, y - 6, 1, 9, V); o(x - 7, y + 7, 15, 2, c);
    },
    (x, y, c) => {  // Hoàng: cuộn trúc giản
      o(x - 12, y - 8, 25, 16, V);
      for (let k = 0; k < 7; k++) { o(x - 11 + k * 3 + 1, y - 7, 2, 14, k % 2 ? "#c9a455" : "#e2c272"); }
      o(x - 11, y - 4, 23, 1, "#7a4a22"); o(x - 11, y + 3, 23, 1, "#7a4a22");
      o(x - 2, y - 2, 5, 5, V); o(x - 1, y - 1, 3, 3, c); o(x, y + 4, 1, 5, c);
    },
    (x, y, c) => {  // Huyền: ngọc giản
      o(x - 5, y - 13, 11, 25, V); o(x - 4, y - 12, 9, 23, "#3f9c8c"); o(x - 3, y - 11, 3, 21, "#8fe4cf");
      o(x - 1, y - 8, 3, 2, c); o(x - 1, y - 3, 3, 3, c); o(x - 1, y + 3, 3, 2, c); o(x - 2, y - 11, 1, 6, "#eafff8");
    },
    (x, y, c, t) => {  // Địa: quang đoàn trong vòng cấm chế
      const bau = (r, m) => { for (let d = -r; d <= r; d++) { const w = Math.round(Math.sqrt(r * r + r - d * d)); o(x - w, y + d, w * 2 + 1, 1, m); } };
      bau(8, "#8a5a14"); bau(7, "#f0b429"); bau(5, "#ffe28a"); bau(3, c);
      for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + t; o(x + Math.cos(a) * 12, y + Math.sin(a) * 12, 2, 2, "#ffe9a8"); }
    },
  ][tang - 1];

  // --- hiệu ứng pixelfx: hào quang từng món, vòng cấm chế khi tầng bị khóa ---
  let lop = null;
  const dai = (hex) => {
    const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    return [-0.82, -0.72, -0.62, -0.5, -0.38, -0.24, 0, 0.7].map((k) =>
      "#" + c.map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k).toString(16).padStart(2, "0")).join(""));
  };
  const nap = async () => {
    const p = "/static/pixelfx/";
    const [core, vong, rieng] = await Promise.all(["core/index.js", "fx/arcane/rune-circle.js", "fx/kho_do/hieu-ung.js"].map((f) => import(p + f)));
    const frame = core.createFrame(W, H), dem = document.createElement("canvas");
    dem.width = W; dem.height = H;
    const d = dem.getContext("2d"), anh = d.createImageData(W, H);
    const tao = (mod, x, y, hex, them) => core.createFx(mod, { x, y, palette: dai(hex).map(core.hex), ...them });
    const hao = BE.slice(0, he.length).map(([x, y], i) => tao(rieng.haoQuang, x, y - 9, MAU_TANG, { n: tang - 1, seed: 5 + i }));
    const an = mo ? null : tao(vong.default || vong, W / 2, 140, MAU_TANG, { light: 0.8 });
    const ve1 = (ds, ten) => {
      core.clearFrame(frame);
      for (const fx of ds) fx.draw(frame, ten);
      core.composite(frame, anh.data, null);
      d.putImageData(anh, 0, 0);
      g.drawImage(dem, 0, 0);
    };
    lop = {
      tien(dt) { for (const fx of hao) fx.update(dt); an?.update(dt); },
      ve(ten) {
        const ds = hao.slice(0, Math.max(0, he.length - trang * 8));
        if (an) ds.push(an);
        ve1(ds, ten);
      },
    };
    if (itDong) { lop.tien(1); ve(0); }
  };

  // --- không khí: đèn chập chờn, bụi (tầng 1, 2), sương (tầng 3), kim quang (tầng 4) ---
  const hat = Array.from({ length: 46 }, (_, i) => ({ x: (i * 97) % W, y: (i * 61) % H, v: 2 + (i % 5), p: i }));
  const khongKhi = (t) => {
    DEN.forEach(([x, y], i) => {
      const sang = 0.1 + 0.05 * Math.sin(t * 7 + i * 2) + 0.03 * Math.sin(t * 17 + i);
      g.globalAlpha = sang; g.fillStyle = tang === 3 ? "#bfffe6" : "#ffcf66";
      for (const r of [12, 7]) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
    });
    for (const h of hat) {
      const len = tang === 4;
      const y = ((h.y + (len ? -1 : 0.35) * h.v * t) % H + H) % H;
      const x = h.x + Math.sin(t * 0.5 + h.p) * 6;
      g.globalAlpha = 0.25 + 0.25 * Math.sin(t * 2 + h.p);
      o(x, y, h.p % 7 ? 1 : 2, h.p % 7 ? 1 : 2, MAU_TANG);
    }
    if (tang === 3) for (let i = 0; i < 7; i++) {
      g.globalAlpha = 0.07;
      const x = ((i * 83 + t * (4 + i % 3)) % (W + 90)) - 70;
      o(x, 214 + (i % 4) * 8, 64, 3, "#cfeee8"); o(x + 12, 211 + (i % 4) * 8, 36, 9, "#cfeee8");
    }
    g.globalAlpha = 1;
  };

  function ve(ms) {
    const t = itDong ? 0 : ms / 1000;
    g.clearRect(0, 0, W, H);
    khongKhi(t);
    lop?.ve("back");
    he.slice(trang * 8, trang * 8 + 8).forEach((h, i) => {
      const [x, y] = BE[i], nhip = Math.round(Math.sin(t * 1.8 + i * 1.3) * 2);
      g.globalAlpha = 0.35; o(x - 7 + Math.abs(nhip), y + 3, 15 - 2 * Math.abs(nhip), 3, V); g.globalAlpha = 1;
      VAT(x, y - 9 + nhip, MAU_HE[[].concat(h)[0]] || "#c9473a", t);
    });
    lop?.ve("front");
  }

  nap().catch((e) => console.warn("pixelfx:", e));
  ve(0);
  if (itDong) return;
  let cuoi = 0;
  const chay = (ms) => {
    if (!cv.isConnected) return;
    if (ms - cuoi > 45) { lop?.tien(cuoi ? Math.min(0.1, (ms - cuoi) / 1000) : 0); ve(ms); cuoi = ms; }
    requestAnimationFrame(chay);
  };
  requestAnimationFrame(chay);
})();
