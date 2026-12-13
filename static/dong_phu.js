// Cảnh Động Phủ vẽ pixel bằng canvas: núi, mây, bệ đá, trận pháp, nhân vật ngồi thiền, linh khí.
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
  const no = ["hap_thu", "len_tang", "dot_pha"].includes(hu) ? performance.now() : -1e9;

  const o = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
  // Hình bầu dục đặc, vẽ từng hàng để mép không bị nhòe.
  const bau = (cx, cy, rx, ry, c) => {
    for (let dy = -ry; dy <= ry; dy++) {
      const dx = Math.round(rx * Math.sqrt(1 - (dy * dy) / (ry * ry + ry)));
      o(cx - dx, cy + dy, dx * 2, 1, c);
    }
  };
  // Vòng trận: các chấm pixel chạy trên đường bầu dục.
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

  const hat = Array.from({ length: 34 }, (_, i) => ({ goc: i * 2.4, pha: (i * 0.173) % 1 }));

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
    // trận pháp
    vong(66, 15, 90, t * 0.25, "#18282b");
    vong(64, 14, 46, t * 0.25, mau, 2);
    vong(44, 10, 30, -t * 0.4, mau);
    vong(30, 7, 8, t * 0.6, "#b98b2e", 3);
    if (coTran) vong(75, 19, 60, -t * 0.3, "#b98b2e", 2);
    // hào quang sau lưng, nhịp thở
    const nhac = Math.round(Math.sin(t * 1.6));
    g.globalAlpha = 0.22 + 0.08 * Math.sin(t * 1.6);
    bau(CX, CY - 20, 26, 28, mau);
    g.globalAlpha = 1;
    bau(CX, CY + 2, 20, 4, "#9aa897");
    nhanVat(nhac);
    // linh khí tụ vào đan điền; vừa hấp thụ thì tuôn mạnh hơn
    const bung = Math.max(0, 1 - (ms - no) / 2200);
    const so = Math.round(14 + 20 * bung);
    for (const h of hat.slice(0, so)) {
      const p = (t * (0.22 + 0.5 * bung) + h.pha) % 1;
      const r = (1 - p) * 90;
      o(CX + Math.cos(h.goc + p * 2) * r, CY - 12 + Math.sin(h.goc + p * 2) * r * 0.55,
        p < 0.6 ? 2 : 1, p < 0.6 ? 2 : 1, bung && h.goc % 2 < 1 ? "#f0c04a" : mau);
    }
  };

  if (itDong) { ve(0); return; }
  let truoc = 0;
  const chay = (ms) => {
    if (!cv.isConnected) return;
    if (ms - truoc > 80) { ve(ms); truoc = ms; }  // khoảng 12 hình mỗi giây cho đúng chất pixel
    requestAnimationFrame(chay);
  };
  ve(performance.now());
  requestAnimationFrame(chay);
})();
