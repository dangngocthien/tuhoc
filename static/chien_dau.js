// Phát lại trận đấu đã được server tính sẵn (#tran-dau[data-tran]): nền lôi đài và nhân vật vẽ ở 768x432,
// chiêu thức pixelfx (static/pixelfx/fx/dien_vo/chieu.js) vẽ ở 384x216 rồi phóng đôi, ánh sáng cộng màu.
(() => {
  const goc = document.currentScript.src.replace(/chien_dau\.js.*$/, "");
  let SAN = 168;  // mặt đất, đổi theo ảnh nền (tran.san)
  const W = 384, H = 216, X = [96, 288], CAO = 80;
  const [THU, DA, DANH, THEM, TRUNG, GUC] = [0, 1, 2, 3, 4, 5];  // thứ tự khung trong static/hinh/khung_dau/*.png
  const HE = { "Kim": ["kim"], "Mộc": ["moc"], "Thủy": ["thuy"], "Hỏa": ["hoa"], "Thổ": ["tho"], "Lôi": ["loi"],
    "Băng": ["bang"], "Phong": ["phong"], "Quang": ["chuong", "holy"], "Ám": ["chuong", "shadow"] };
  const MAU_HE = { "Kim": "gold", "Mộc": "leaf", "Thủy": "water", "Hỏa": "fire", "Thổ": "earth", "Lôi": "electric",
    "Băng": "ice", "Phong": "heal", "Quang": "holy", "Ám": "shadow" };
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const kep = (v) => Math.max(0, Math.min(1, v));

  const tam = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  const anh = (src) => new Promise((ok) => { const i = new Image(); i.onload = i.onerror = () => ok(i); i.src = src; });
  // Âm thanh trong static/am_thanh/tran/ (tạo bằng tao_am_thanh.py). Theo nút tắt tiếng ở Cài Đặt.
  const TIENG = ["kim", "moc", "thuy", "hoa", "tho", "loi", "bang", "phong", "chuong", "van_kiem",
    "chem", "ne", "trung", "chi_mang", "guc", "bat_dau", "thang", "thua"];
  const kho = {};
  const tatTieng = () => { try { return localStorage.getItem("tat_tieng") === "1"; } catch { return false; } };
  const napTieng = () => {
    if (!window.Howl) return;
    for (const ten of TIENG) kho[ten] = kho[ten] || new Howl({ src: [document.body.dataset.amThanh + "tran/" + ten + ".wav"], volume: 0.55 });
  };
  const mucTieng = () => { try { return +(localStorage.getItem("am_hieu_ung") ?? 80) / 100; } catch { return 0.8; } };
  const phat = (ten) => { if (!tatTieng()) { kho[ten]?.volume(0.7 * mucTieng()); kho[ten]?.play(); } };
  const imTieng = () => Object.values(kho).forEach((h) => h.stop());

  // Chọn đòn nào diễn chiêu lớn, đòn nào giao thủ nhanh, để trận dài nhất khoảng 15 giây.
  function dienBien(nk) {
    const don = nk.slice(1), lon = new Set(), ra = [];
    for (const ben of [0, 1]) { const i = don.findIndex((d) => d.ben === ben && d.loai !== "ne"); if (i >= 0) lon.add(i); }
    don.map((d, i) => (d.loai === "chi_mang" ? i : -1)).filter((i) => i >= 0).slice(0, 2).forEach((i) => lon.add(i));
    lon.add(don.length - 1);
    const nhanh = don.map((_, i) => i).filter((i) => !lon.has(i));
    const buoc = Math.max(1, nhanh.length / 18), giu = new Set();
    for (let k = 0; k < nhanh.length; k += buoc) giu.add(nhanh[Math.floor(k)]);
    let gop = [0, 0];  // sát thương của các đòn bị lược cộng vào đòn sau cùng phía
    don.forEach((d, i) => {
      if (lon.has(i) || giu.has(i)) {
        ra.push({ ...d, st: d.loai === "ne" ? 0 : d.st + gop[d.ben], lon: lon.has(i) });
        if (d.loai !== "ne") gop[d.ben] = 0;
      } else gop[d.ben] += d.st;
    });
    return ra;
  }

  async function chay(tran) {
    napTieng();
    SAN = tran.san || 168;
    const [px, mod, nen, ...hinh] = await Promise.all([
      import(goc + "pixelfx/core/index.js"), import(goc + "pixelfx/fx/dien_vo/chieu.js"),
      anh(tran.nen || goc + "hinh/canh/dien_vo_truong.webp"), anh(tran.ta.hinh), anh(tran.dich.hinh)]);
    const { createFrame, clearFrame, createFx, PAL } = px;
    const ben = [tran.ta, tran.dich];

    const lop = document.createElement("div");
    lop.className = "cd-lop";
    lop.innerHTML = `<div class="cd-san"><canvas width="${W * 2}" height="${H * 2}"></canvas>
      <div class="cd-ben trai"><b></b><div class="cd-thanh"><i class="cd-tre"></i><i class="cd-mau"></i></div></div>
      <div class="cd-ben phai"><b></b><div class="cd-thanh"><i class="cd-tre"></i><i class="cd-mau"></i></div></div>
      <div class="cd-chieu"></div>
      <button type="button" class="ghost cd-bo">Bỏ qua ▶▶</button>
      <div class="cd-kq" hidden><h3></h3><p></p><button type="button" class="primary">Tiếp tục</button></div></div>`;
    document.body.appendChild(lop);
    const q = (s) => lop.querySelector(s), san = q(".cd-san"), chu = q(".cd-chieu");
    const o = lop.querySelectorAll(".cd-ben");
    ben.forEach((b, i) => (o[i].querySelector("b").textContent = b.ten + " · hệ " + b.he));
    const mau = [100, 100];
    const datMau = (i, v) => { mau[i] = v; o[i].querySelectorAll("i").forEach((e) => (e.style.width = v + "%")); };

    const g = q("canvas").getContext("2d");
    const frame = createFrame(W, H), cMau = tam(W, H), cSang = tam(W, H), bong = tam(1, 1);
    const gm = cMau.getContext("2d"), gs = cSang.getContext("2d"), gb = bong.getContext("2d");
    const im = gm.createImageData(W, H), is = gs.createImageData(W, H);
    const im32 = new Uint32Array(im.data.buffer), is32 = new Uint32Array(is.data.buffer);

    let fx = [], t = 0, dung = 0, rung = 0, chop = 0, xong = false, ketAt = -1, dong = false;
    const hen = [];  // việc hẹn giờ theo thời gian trận (đứng khi hit-stop)
    const sau = (tre, viec) => hen.push({ luc: t + tre, viec });
    const nv = [0, 1].map(() => ({ ra: -9, danh: 0.5, trung: -9, ne: -9, lao: -9, manh: 0, nga: -9 }));

    const soBay = (i, text, cls) => {
      const e = document.createElement("div");
      e.className = "cd-so " + cls;
      e.textContent = text;
      e.style.left = ((X[i] + (Math.random() * 24 - 12)) / W) * 100 + "%";
      e.style.top = ((SAN - CAO - 4 - Math.random() * 10) / H) * 100 + "%";
      san.appendChild(e);
      setTimeout(() => e.remove(), 950);
    };

    const tao = (ten, i, he, them) => {
      const m = mod.CHIEU[ten];
      const palette = PAL[MAU_HE[he]] || m.meta.options.palette;
      const f = createFx(m, { x: X[i], y: SAN, flip: i === 1, dist: X[1] - X[0], ...(ten === "thang" ? {} : { palette }), ...them });
      fx.push(f);
      return f;
    };

    // Kết quả một đòn: máu, số, rung, dừng hình.
    const apDung = (d, lon) => {
      const thu = 1 - d.ben, moi = [d.ta, d.dich];
      if (d.loai === "ne") { soBay(thu, "Né!", "ne"); return; }
      phat(d.loai === "chi_mang" ? "chi_mang" : "trung");
      const cm = d.loai === "chi_mang";
      nv[thu].trung = t; nv[thu].manh = cm ? 2 : lon ? 1 : 0.5;
      soBay(thu, (cm ? "Chí mạng " : "") + "-" + d.st, cm ? "chi-mang" : "");
      for (const i of [0, 1]) {
        if (moi[i] > mau[i]) soBay(i, "Hồi khí", "hoi");
        datMau(i, moi[i]);
      }
      dung = cm ? 0.16 : lon ? 0.08 : 0.03;
      rung = cm ? 0.35 : lon ? 0.2 : 0.08;
      if (cm) chop = 0.12;
    };

    const ds = dienBien(tran.nhat_ky);
    const mo = tran.nhat_ky[0];
    let k = 0;
    const tiep = () => {
      if (k >= ds.length) { sau(0.35, ketThuc); return; }
      const d = ds[k++], thu = 1 - d.ben, he = ben[d.ben].he;
      if (d.lon) {
        const cm = d.loai === "chi_mang";
        const ten = cm ? "van_kiem" : (HE[he] || ["chuong"])[0];
        const meta = mod.CHIEU[ten].meta;
        chu.textContent = ben[d.ben].ten + ": " + (!cm && d.ben === 1 && ben[1].cong_phap ? ben[1].cong_phap : meta.name);
        chu.classList.toggle("chi-mang", cm);
        nv[d.ben].ra = t; nv[d.ben].danh = meta.impact;
        tao(ten, d.ben, he);
        phat(ten);
        if (d.loai === "ne") sau(meta.impact - 0.2, () => { nv[thu].ne = t; phat("ne"); });
        sau(meta.impact, () => apDung(d, true));
        sau(meta.impact + (cm ? 0.6 : 0.45), tiep);
      } else {
        chu.textContent = "";
        nv[d.ben].lao = t;
        if (d.loai === "ne") sau(0.02, () => { nv[thu].ne = t; phat("ne"); });
        sau(0.14, () => { if (d.loai !== "ne") { tao("chem", d.ben, he, { seed: k }); phat("chem"); } });
        sau(0.22, () => apDung(d, false));
        sau(0.36, tiep);
      }
    };

    const ketThuc = () => {
      if (xong) return;
      xong = true;
      hen.length = 0;
      ketAt = t;
      chu.textContent = "";
      q(".cd-bo").hidden = true;
      const cuoi = tran.nhat_ky[tran.nhat_ky.length - 1];
      datMau(0, cuoi.ta); datMau(1, cuoi.dich);
      const thuaBen = tran.thang ? 1 : 0;
      nv[thuaBen].nga = t;
      phat("guc");
      tao("thang", 1 - thuaBen, ben[1 - thuaBen].he, { x: X[1 - thuaBen] });
      setTimeout(() => {
        if (dong) return;
        phat(tran.thang ? "thang" : "thua");
        q(".cd-kq h3").textContent = tran.thang ? "Chiến thắng" : "Bại trận";
        q(".cd-kq p").textContent = tran.tin;
        q(".cd-kq").hidden = false;
        q(".cd-kq button").focus();
      }, 900);
    };

    const thoat = () => { dong = true; imTieng(); lop.remove(); removeEventListener("keydown", phim); };
    const boQua = () => { fx = []; imTieng(); ketThuc(); };
    const phim = (e) => { if (e.key === "Escape") xong ? thoat() : boQua(); };
    addEventListener("keydown", phim);
    q(".cd-bo").onclick = boQua;
    q(".cd-kq button").onclick = thoat;

    // Chọn khung hình theo việc đang làm (tính bằng giây từ lúc bắt đầu việc đó).
    const chonKhung = (s) => {
      if (s.nga >= 0) return t - s.nga < 0.22 ? TRUNG : GUC;
      if (t - s.trung >= 0 && t - s.trung < 0.4) return TRUNG;
      const lao = t - s.lao, ra = t - s.ra;
      if (lao >= 0 && lao < 0.36) return lao < 0.12 ? DA : lao < 0.26 ? DANH : THEM;
      if (ra >= 0 && ra < s.danh + 0.35) return ra < s.danh * 0.55 ? DA : ra < s.danh + 0.1 ? DANH : THEM;
      return THU;
    };

    // Vẽ một người: đứng thở, ra đòn, lao tới, lùi né, giật khi trúng, gục khi thua.
    const veNguoi = (i) => {
      const s = nv[i], img = hinh[i], huong = i ? -1 : 1;
      if (!img.width) return;
      const w = img.width / 6, h = img.height, k = chonKhung(s);
      let x = X[i], y = SAN + (k === THU ? Math.round(Math.sin(t * 3 + i * 2) * 0.8) : 0), mo = 1;
      const lao = (t - s.lao) / 0.36, ne = (t - s.ne) / 0.55, trung = (t - s.trung) / 0.3, ra = (t - s.ra) / (s.danh + 0.35);
      if (ra >= 0 && ra < 1) x += huong * 8 * Math.sin(ra * Math.PI);
      if (lao >= 0 && lao < 1) x += huong * (X[1] - X[0] - 62) * Math.sin(lao * Math.PI) ** 0.7;
      if (ne >= 0 && ne < 1) { x -= huong * 30 * Math.sin(ne * Math.PI); y -= 14 * Math.sin(ne * Math.PI); }
      if (trung >= 0 && trung < 1) x -= huong * (1 - trung) * 7 * (s.manh + 0.3);
      if (s.nga >= 0) { const n = kep((t - s.nga) / 0.4); x -= huong * 16 * n; mo = 1 - 0.2 * n; }
      bong.width = w; bong.height = h;  // đặt lại cỡ cũng là xóa canvas
      gb.drawImage(img, k * w, 0, w, h, 0, 0, w, h);
      if (trung >= 0 && trung < 0.45 && s.nga < 0) {  // nháy trắng
        gb.globalCompositeOperation = "source-atop";
        gb.fillStyle = trung < 0.22 ? "#fff" : "#ff6a50";
        gb.fillRect(0, 0, w, h);
      }
      g.fillStyle = "rgba(0,0,0,0.4)";
      g.beginPath(); g.ellipse(x * 2, SAN * 2, k === GUC ? 66 : 44, 8, 0, 0, Math.PI * 2); g.fill();
      const ve = (dx, a) => {
        g.globalAlpha = a * mo;
        g.drawImage(bong, Math.round((x + dx) * 2 - w / 2), Math.round(y * 2) - h + 2);
        g.globalAlpha = 1;
      };
      if ((lao >= 0 && lao < 0.6) || (ne >= 0 && ne < 0.6)) {  // tàn ảnh
        const d = lao >= 0 && lao < 0.6 ? -huong : huong;
        ve(d * 22, 0.18); ve(d * 11, 0.35);
      }
      ve(0, 1);
    };

    const veFx = (tang) => {
      clearFrame(frame);
      for (const f of fx) f.draw(frame, tang);
      im32.set(frame.color); is32.set(frame.light);
      gm.putImageData(im, 0, 0); gs.putImageData(is, 0, 0);
      g.imageSmoothingEnabled = false;
      g.drawImage(cMau, 0, 0, W * 2, H * 2);
      g.globalCompositeOperation = "lighter";
      g.drawImage(cSang, 0, 0, W * 2, H * 2);
      g.globalCompositeOperation = "source-over";
    };

    let truoc = performance.now();
    const khung = (nay) => {
      if (dong || !lop.isConnected) return;
      const dt = Math.min(0.05, Math.max(0, (nay - truoc) / 1000));
      truoc = nay;
      if (dung > 0) dung -= dt;
      else {
        t += dt;
        for (let i = hen.length - 1; i >= 0; i--) if (hen[i] && t >= hen[i].luc) hen.splice(i, 1)[0].viec();
        for (const f of fx) f.update(dt);
        fx = fx.filter((f) => !f.done());
      }
      rung = Math.max(0, rung - dt);
      chop = Math.max(0, chop - dt);
      g.save();
      if (rung > 0 && !itDong) g.translate(Math.round((Math.random() - 0.5) * rung * 40), Math.round((Math.random() - 0.5) * rung * 30));
      g.imageSmoothingEnabled = true;
      g.drawImage(nen, -16, -9, W * 2 + 32, H * 2 + 18);
      g.fillStyle = `rgba(6,8,22,${tran.toi ?? 0.5})`;  // tối nền cho chiêu nổi lên
      g.fillRect(-16, -9, W * 2 + 32, H * 2 + 18);
      veFx("back");
      veNguoi(0); veNguoi(1);
      veFx("front");
      g.restore();
      if (chop > 0 && !itDong) { g.fillStyle = `rgba(255,255,255,${chop * 4})`; g.fillRect(0, 0, W * 2, H * 2); }
      requestAnimationFrame(khung);
    };
    requestAnimationFrame(khung);

    datMau(0, mo.ta);
    if (mo.dich < 100) sau(0.3, () => soBay(1, "Phù chú!", "chi-mang"));
    sau(0.3, () => datMau(1, mo.dich));
    if (itDong) ketThuc();
    else { phat("bat_dau"); sau(0.6, tiep); }
  }

  const kiemTra = () => {
    const e = document.querySelector("#tran-dau:not([data-chay])");
    if (!e) return;
    e.dataset.chay = "1";
    chay(JSON.parse(e.dataset.tran)).catch((loi) => console.error("Không phát được trận đấu:", loi));
  };
  document.body.addEventListener("htmx:afterSwap", kiemTra);
  kiemTra();
})();
