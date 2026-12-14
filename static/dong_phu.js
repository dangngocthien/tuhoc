// Cảnh Động Phủ vẽ pixel bằng canvas: núi, mây, bệ đá, nhân vật ngồi thiền.
// Hiệu ứng (trận pháp, linh khí, hấp thụ, lên tầng, đột phá) dùng pixelfx trong static/pixelfx/.
(() => {
  const cv = document.querySelector("canvas.dp-pixel:not([data-chay])");
  if (!cv) return;
  cv.dataset.chay = "1";
  const g = cv.getContext("2d");
  const W = cv.width, H = cv.height, CX = W / 2, CY = 106;
  const MAU_HE = { "Kim": "#e8d27a", "Mộc": "#5fae5a", "Thủy": "#4d9bd1", "Hỏa": "#d9643a", "Thổ": "#b98b2e",
    "Phong": "#6fd0b4", "Lôi": "#9a7be0", "Băng": "#8fd4ee" };
  const mau = MAU_HE[cv.dataset.he] || "#6fd0b4";
  const coTran = cv.dataset.tran === "1";
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hu = document.querySelector("[data-hieu-ung]")?.dataset.hieuUng;

  const o = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
  // Hình bầu dục đặc, vẽ từng hàng để mép không bị nhòe.
  const bau = (cx, cy, rx, ry, c) => {
    for (let dy = -ry; dy <= ry; dy++) {
      const dx = Math.round(rx * Math.sqrt(1 - (dy * dy) / (ry * ry + ry)));
      o(cx - dx, cy + dy, dx * 2, 1, c);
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
    o(x + 6, y, 14, 3, "#f4efd8");
    o(x, y + 3, 28, 4, "#f4efd8");
    o(x + 4, y + 7, 20, 2, "#dfe8d4");
  };
  const tung = (x, y, huong) => {
    o(x, y, 2, 16, "#5b4632");
    o(x + huong * 2, y + 4, 3, 2, "#5b4632");
    for (const [dx, dy, r] of [[0, -1, 11], [huong * 6, 5, 8], [-huong * 4, 8, 6]]) {
      bau(x + dx, y + dy, r, 3, "#1f5c4e");
      o(x + dx - r + 3, y + dy - 3, r, 1, "#2c7a68");
    }
  };

  const nhanVat = (nhac) => {
    const y = CY - 34 + nhac, v = "#18282b", ao = "#2c7a68", aoT = "#1f5c4e", da = "#e8b98c", toc = "#2b2320";
    // chân xếp bằng
    o(CX - 17, y + 27, 34, 8, v); o(CX - 16, y + 28, 32, 6, aoT); o(CX - 5, y + 30, 10, 3, ao);
    // thân và tay áo
    o(CX - 10, y + 14, 20, 15, v); o(CX - 9, y + 15, 18, 13, ao);
    o(CX - 14, y + 18, 5, 11, v); o(CX - 13, y + 19, 4, 9, aoT);
    o(CX + 9, y + 18, 5, 11, v); o(CX + 9, y + 19, 4, 9, aoT);
    // cổ áo, đai, tay kết ấn
    for (let i = 0; i < 5; i++) { o(CX - 5 + i, y + 15 + i, 2, 1, "#f4efd8"); o(CX + 3 - i, y + 15 + i, 2, 1, "#f4efd8"); }
    o(CX - 9, y + 24, 18, 2, "#b98b2e");
    o(CX - 4, y + 26, 8, 4, v); o(CX - 3, y + 27, 6, 2, da);
    // đầu, tóc, búi, mắt nhắm
    o(CX - 8, y + 1, 16, 14, v); o(CX - 7, y + 2, 14, 12, da);
    o(CX - 7, y + 2, 14, 4, toc); o(CX - 7, y + 6, 2, 5, toc); o(CX + 5, y + 6, 2, 5, toc);
    o(CX - 4, y - 4, 8, 6, v); o(CX - 3, y - 3, 6, 5, toc); o(CX - 5, y, 10, 1, "#b98b2e");
    o(CX - 4, y + 9, 3, 1, v); o(CX + 1, y + 9, 3, 1, v); o(CX - 1, y + 12, 2, 1, "#a8684a");
  };

  // --- Hiệu ứng pixelfx: nạp bất đồng bộ, cảnh vẫn vẽ trong lúc chờ. ---
  let lop = null;  // { truoc, ve(lop, dt) }
  // Dải 8 màu từ tối tới sáng quanh màu hệ; bậc 5, 6 giữ đậm để nổi trên nền nhạt.
  const dai = (hex) => {
    const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    return [-0.82, -0.72, -0.62, -0.5, -0.38, -0.24, 0, 0.7].map((k) =>
      "#" + c.map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k).toString(16).padStart(2, "0")).join(""));
  };
  const napHieuUng = async () => {
    const goc = "/static/pixelfx/";
    const [core, vongPhu, noLinh, cotSang, rieng] = await Promise.all([
      "core/index.js", "fx/arcane/rune-circle.js", "fx/arcane/mana-burst.js", "fx/arcane/magic-circle-cast.js",
      "fx/dong_phu/hieu-ung.js",
    ].map((f) => import(goc + f)));
    const { createFrame, clearFrame, createFx, composite } = core;
    const frame = createFrame(W, H), dem = document.createElement("canvas");
    dem.width = W; dem.height = H;
    const d = dem.getContext("2d"), anh = d.createImageData(W, H);
    const he = dai(mau), vang = dai("#f0b429");
    const tao = (mod, x, y, palette, them) => createFx(mod, { x, y, palette: palette.map(core.hex), ...them });
    const ds = [tao(vongPhu, CX, CY, he, { light: 0.6 })];
    if (coTran) ds.push(tao(rieng.tranNgoai, CX, CY, vang));
    ds.push(tao(rieng.tuKhi, CX, CY - 12, he));
    const hen = [];  // hiệu ứng chạy một lần: [sau bao giây, tạo]
    if (!itDong) {
      if (hu === "hap_thu" || hu === "len_tang") {
        ds.push(tao(rieng.bung, CX, CY - 12, he));
        hen.push([1.3, () => tao(noLinh, CX, CY + 16, he)]);
      }
      if (hu === "len_tang") hen.push([1.5, () => tao(rieng.lenTang, CX, CY, vang)]);
      if (hu === "dot_pha") {
        ds.push(tao(cotSang, CX, CY, vang), tao(rieng.bung, CX, CY - 12, vang));
        hen.push([1.55, () => tao(noLinh, CX, CY + 16, vang, { light: 0.45 })], [2.2, () => tao(rieng.lenTang, CX, CY, vang)]);
      }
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
        for (let i = 3, n = W * 24 * 4; i < n; i += 4) anh.data[i] *= Math.floor(i / 4 / W) / 24;  // cột sáng mờ dần ở mép trên
        d.putImageData(anh, 0, 0);
        g.drawImage(dem, 0, 0);
      },
    };
    if (itDong) { lop.tien(1); ve(0); }
  };

  const ve = (ms) => {
    const t = itDong ? 0 : ms / 1000;
    g.clearRect(0, 0, W, H);
    // mặt trời, núi xa, núi gần, mây trôi
    bau(W - 34, 24, 10, 10, "#f0dc9a");
    nui([[32, 40, 30], [78, 58, 26], [W - 62, 34, 34], [W - 22, 62, 24]], 108, "#a9cbb8", "#f4efd8");
    nui([[14, 66, 24], [52, 82, 22], [W - 40, 74, 28]], 116, "#72a893");
    // chân núi tan vào sương kiểu chấm xen kẽ
    for (let y = 92; y < 116; y++) {
      const buoc = y < 100 ? 4 : y < 108 ? 2 : 1;
      for (let x = (y * 2) % buoc; x < W; x += buoc) g.clearRect(x, y, 1, 1);
    }
    may(((t * 3 + 20) % (W + 40)) - 30, 30);
    may(((t * 2 + 130) % (W + 40)) - 30, 56);
    // bệ đá
    bau(CX, CY + 14, 80, 20, "#18282b");
    bau(CX, CY + 10, 80, 20, "#5f716c");
    bau(CX, CY + 2, 80, 22, "#18282b");
    bau(CX, CY + 1, 78, 20, "#b9c2b4");
    bau(CX, CY, 72, 17, "#cdd3c2");
    for (const x of [-62, -34, 6, 40, 66]) o(CX + x, CY + 24 - (Math.abs(x) >> 3), 1, 6, "#46595c");
    tung(16, 108, 1);
    tung(W - 18, 112, -1);
    const nhac = Math.round(Math.sin(t * 1.6));
    lop?.ve("back");
    bau(CX, CY + 2, 20, 4, "#9aa897");
    nhanVat(nhac);
    lop?.ve("front");
  };

  napHieuUng().catch((e) => console.warn("pixelfx:", e));
  if (itDong) { ve(0); return; }
  let truoc = 0;
  const chay = (ms) => {
    if (!cv.isConnected) return;
    if (ms - truoc > 45) {  // khoảng 20 hình mỗi giây
      lop?.tien(truoc ? Math.min(0.1, (ms - truoc) / 1000) : 0);
      ve(ms); truoc = ms;
    }
    requestAnimationFrame(chay);
  };
  ve(performance.now());
  requestAnimationFrame(chay);
})();
