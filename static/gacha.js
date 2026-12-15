// Hoạt cảnh quay linh căn: mưa sao băng theo màu bậc, chớp sáng, lật từng thẻ, sao hiện từng ngôi.
// Bấm / Enter / Space: đi tiếp. "Bỏ qua" / Esc: nhảy tới 5 sao chưa xem, không có thì đóng.
// Xem thử trong console: GACHA.thu(10) hoặc GACHA.thu(1) (không đổi linh căn).
(() => {
  const MAU = { 2: "#7fa89a", 3: "#5aa8e6", 4: "#b887f0", 5: "#f0c04a" };
  const ANH_HE = { "Kim": "kim", "Mộc": "moc", "Thủy": "thuy", "Hỏa": "hoa", "Thổ": "tho", "Lôi": "loi", "Băng": "bang", "Phong": "phong", "Quang": "quang", "Ám": "am" };
  const TI_LE_LAT_KEO = 0.6; // 5 sao: tỉ lệ giả làm 4 sao rồi mới lật sang vàng
  const BAY = 1150, SO_LE = 95, CHO_DINH = 550, CHOP = 500, CACH = 230, NGUNG = 800; // thời lượng (ms)
  const HINH_SAO = ["....#....", "...###...", "...###...", "#########", ".#######.", "..#####..", "..#####..", ".###.###.", ".##...##."];
  let dong = null; // đóng hoạt cảnh đang chạy

  // Ảnh ngôi sao pixel theo màu (viền tối 1 điểm).
  const khoSao = {};
  const anhSao = (mau) => {
    if (khoSao[mau]) return khoSao[mau];
    const cv = document.createElement("canvas");
    cv.width = cv.height = 11;
    const c = cv.getContext("2d");
    const to = (dx, dy, m) => {
      c.fillStyle = m;
      HINH_SAO.forEach((hang, y) => [...hang].forEach((k, x) => k === "#" && c.fillRect(x + 1 + dx, y + 1 + dy, 1, 1)));
    };
    [[-1, 0], [1, 0], [0, -1], [0, 1]].forEach(([x, y]) => to(x, y, "#10181c"));
    to(0, 0, mau);
    c.fillStyle = "#ffffff";
    c.fillRect(5, 3, 1, 2);
    return (khoSao[mau] = cv.toDataURL());
  };

  const tao = (the, lop, chu) => {
    const e = document.createElement(the);
    if (lop) e.className = lop;
    if (chu) e.textContent = chu;
    return e;
  };

  const chay = ({ ds, anh, phat = () => {}, no = () => {} } = {}) => {
    dong?.();
    const kq = document.getElementById("gacha-kq")?.dataset;
    ds = ds || (kq && JSON.parse(kq.ds));
    anh = anh || kq?.anh || "/static/hinh/he/";
    if (!ds?.length) return;
    const cao = Math.max(...ds.map((k) => k.sao));
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { phat(cao >= 4 ? "ra_hiem" : "ra_thuong"); return; }

    const lat = ds.map((k) => k.sao === 5 && Math.random() < TI_LE_LAT_KEO);
    const mauDau = ds.map((k, i) => MAU[lat[i] ? 4 : k.sao]);
    const dinh = ds.findIndex((k) => k.sao === cao); // sao băng to nhất, rơi cuối cùng

    const lop = tao("div", "quay-canh");
    lop.tabIndex = -1;
    lop.setAttribute("role", "dialog");
    lop.setAttribute("aria-label", "Kết quả quay linh căn");
    const cv = tao("canvas");
    const the = tao("div", "quay-the");
    const hangSao = tao("div", "quay-sao");
    const hangHe = tao("div", "quay-he");
    const tenHe = tao("strong");
    const tenBac = tao("span");
    the.append(hangSao, hangHe, tenHe, tenBac);
    the.hidden = true;
    const dem = tao("div", "quay-dem");
    const boQua = tao("button", "quay-bo", "Bỏ qua");
    boQua.type = "button";
    const nhac = tao("p", "quay-nhac", "Bấm để tiếp tục");
    lop.append(cv, the, dem, boQua, nhac);
    document.body.appendChild(lop);
    lop.focus();

    const c = cv.getContext("2d");
    let w, h;
    const doCo = () => { w = cv.width = Math.ceil(innerWidth / 4); h = cv.height = Math.ceil(innerHeight / 4); };
    doCo();
    const o = (x, y, co, mau) => { c.fillStyle = mau; c.fillRect(Math.round(x), Math.round(y), co, co); };
    const ngau = (a, b) => a + Math.random() * (b - a);
    const troi = Array.from({ length: 120 }, () => [Math.random(), Math.random() * 0.82, ngau(0, 6)]);
    let hat = []; // tia lửa và đốm sáng: {x, y, vx, vy, song, mau, co}

    // Điểm rơi rải ngang màn hình; sao đỉnh rơi ngay giữa.
    const thuTu = ds.map((_, i) => i).filter((i) => i !== dinh).sort(() => Math.random() - 0.5);
    const sao = thuTu.map((i, n) => ({
      mau: mauDau[i], tre: 250 + n * SO_LE, co: 1, dx: (n + 0.5) / thuTu.length * 0.9 + 0.05, dy: ngau(0.6, 0.8),
    }));
    sao.push({ mau: mauDau[dinh], tre: 250 + thuTu.length * SO_LE + (thuTu.length ? CHO_DINH : 0), co: 2, dx: 0.5, dy: 0.55 });
    const tChop = sao[sao.length - 1].tre + BAY + 350;

    let pha = "mua"; // "mua": mưa sao băng, "the": đang lật thẻ
    let t0 = performance.now();
    let truoc = t0;
    let khung = 0;
    let i = 0;
    let soSao = 0;
    let buoc = 0; // thẻ: 0 đang hiện sao, 1 đang rung chờ lật, 2 đã xong
    let mocLat = 0;
    let chopMau = "#ffffff";
    let tChopThe = -1e9;
    const daXem = new Set();

    const noHat = (x, y, mau, so, manh) => {
      for (let n = 0; n < so; n++) {
        const goc = ngau(0, Math.PI * 2), v = ngau(0.3, 1) * manh;
        hat.push({ x, y, vx: Math.cos(goc) * v, vy: Math.sin(goc) * v, song: ngau(400, 900), mau: n % 4 ? mau : "#ffffff", co: n % 5 ? 2 : 3 });
      }
    };

    const datMau = (mau) => { lop.style.setProperty("--mau", mau); };
    const themSao = () => {
      const img = tao("img");
      img.src = anhSao(hangSao.dataset.mau);
      img.alt = "";
      hangSao.appendChild(img);
    };

    const hienThe = (n) => {
      pha = "the";
      i = n;
      daXem.add(i);
      t0 = performance.now();
      soSao = 0;
      buoc = 0;
      hat = [];
      const k = ds[i];
      datMau(mauDau[i]);
      hangSao.dataset.mau = mauDau[i];
      hangSao.replaceChildren();
      hangHe.replaceChildren(...k.he.map((ten) => {
        const img = tao("img");
        img.src = anh + ANH_HE[ten] + ".png";
        img.alt = ten;
        return img;
      }));
      tenHe.textContent = k.he.join(" · ");
      tenBac.textContent = `${k.ten} ×${k.he_so}`;
      the.hidden = false;
      the.classList.remove("vao", "rung");
      void the.offsetWidth; // chạy lại hoạt ảnh vào
      the.classList.add("vao");
      dem.textContent = ds.length > 1 ? `${i + 1} / ${ds.length}` : "";
      nhac.textContent = "";
      chopMau = mauDau[i];
      tChopThe = t0;
    };

    // Kết thúc việc lật thẻ hiện tại: đủ sao, đúng màu.
    const xongThe = () => {
      if (buoc === 2) return;
      const k = ds[i];
      buoc = 2;
      the.classList.remove("rung");
      if (hangSao.dataset.mau !== MAU[k.sao]) {
        hangSao.dataset.mau = MAU[k.sao];
        [...hangSao.children].forEach((img) => (img.src = anhSao(MAU[k.sao])));
      }
      while (hangSao.children.length < k.sao) themSao();
      datMau(MAU[k.sao]);
      nhac.textContent = i < ds.length - 1 ? "Bấm để tiếp tục" : "Bấm để đóng";
      window.AmThanh?.dung();
      phat(k.sao >= 4 ? "ra_hiem" : "ra_thuong");
      if (k.sao >= 4) no(k.sao === 5 ? 260 : 100, k.sao === 5 ? ["#f0c04a", "#fff3c4"] : ["#b887f0", "#e9d8ff"]);
      noHat(w / 2, h / 2, MAU[k.sao], k.sao * 14, 0.14);
    };

    const tiep = () => {
      if (pha === "mua") hienThe(0);
      else if (buoc < 2) xongThe();
      else if (i < ds.length - 1) hienThe(i + 1);
      else dong();
    };
    const nhayQua = () => {
      window.AmThanh?.dung();
      const n = ds.findIndex((k, j) => k.sao === 5 && !daXem.has(j));
      if (n >= 0) hienThe(n);
      else dong();
    };

    const veNen = (luc) => {
      const dai = ["#070d18", "#0a1322", "#0e1a2d", "#132338", "#1a2e43", "#233b4d"];
      dai.forEach((m, n) => { c.fillStyle = m; c.fillRect(0, Math.floor((n * h) / dai.length), w, Math.ceil(h / dai.length)); });
      troi.forEach(([x, y, p]) => {
        const s = Math.sin(luc / 350 + p);
        if (s > -0.4) o(x * w, y * h, s > 0.92 ? 2 : 1, s > 0.6 ? "#ffffff" : "#7f97ab");
      });
      // Hai lớp núi pixel dưới chân trời.
      [["#14282f", 0.82, 0.09, 37, 3], ["#0b191d", 0.9, 0.07, 23, 11]].forEach(([mau, nen, bien, chuKy, lech]) => {
        c.fillStyle = mau;
        for (let x = 0; x < w; x += 2) {
          const t = Math.abs((((x + lech) / chuKy) % 1) * 2 - 1) * 0.7 + Math.abs((((x * 1.9 + lech) / chuKy) % 1) * 2 - 1) * 0.3;
          const y = Math.round(h * (nen - bien * (1 - t)));
          c.fillRect(x, y, 2, h - y);
        }
      });
    };

    const veMua = (t, dt) => {
      sao.forEach((s) => {
        const p = (t - s.tre) / BAY;
        if (p < 0) return;
        const x1 = s.dx * w, y1 = s.dy * h;
        const x0 = x1 + w * 0.45, y0 = y1 - h * 0.8;
        if (p < 1) {
          const q = p ** 1.6;
          const duoi = s.co > 1 ? 52 : 34;
          for (let n = duoi; n >= 0; n--) {
            const r = q - n * 0.011;
            if (r < 0) continue;
            const lac = n > 3 ? ngau(-1.5, 1.5) : 0;
            const co = (n < 3 ? 4 : n < duoi / 2 ? 3 : 2) * (s.co > 1 ? 2 : 1);
            c.globalAlpha = 1 - n / (duoi + 2);
            o(x0 + (x1 - x0) * r + lac - co / 2, y0 + (y1 - y0) * r + lac - co / 2, co, n ? s.mau : "#ffffff");
          }
          c.globalAlpha = 1;
        } else {
          if (!s.roi) { s.roi = true; noHat(x1, y1, s.mau, s.co > 1 ? 60 : 18, s.co > 1 ? 0.13 : 0.07); }
          // Vòng sáng lan ra chỗ rơi và đốm còn lại.
          const l = (p - 1) * 2.2;
          if (l < 1) {
            const r = l * (s.co > 1 ? 45 : 20);
            for (let g = 0; g < 6.28; g += 0.22) o(x1 + Math.cos(g) * r, y1 + Math.sin(g) * r * 0.45, 2, s.mau);
          }
          const nhip = Math.floor(t / 180) % 2;
          o(x1 - s.co - nhip, y1 - s.co - nhip, (s.co + nhip) * 2, s.mau);
          o(x1 - 1, y1 - 1, 2, "#ffffff");
        }
      });
    };

    const veSauThe = (luc) => {
      const mau = lop.style.getPropertyValue("--mau");
      const bac = ds[i].sao;
      const so = bac >= 4 ? 18 : 12;
      for (let n = 0; n < so; n++) {
        const g = (n / so) * Math.PI * 2 + luc / 2200;
        c.globalAlpha = 0.16 + (bac - 2) * 0.05;
        c.fillStyle = mau;
        c.beginPath();
        c.moveTo(w / 2, h / 2);
        c.arc(w / 2, h / 2, Math.hypot(w, h), g, g + Math.PI / so);
        c.fill();
      }
      c.globalAlpha = 1;
      // Đốm sáng bay lên.
      if (Math.random() < 0.15 * (bac - 1)) hat.push({ x: ngau(0, w), y: h, vx: 0, vy: -ngau(0.02, 0.06), song: 2500, mau, co: Math.random() < 0.3 ? 2 : 1 });
    };

    const ve = (luc) => {
      const t = luc - t0;
      const dt = Math.min(luc - truoc, 50);
      truoc = luc;
      c.save();
      if (buoc === 1) c.translate(Math.round(ngau(-2, 2)), Math.round(ngau(-2, 2)));
      veNen(luc);
      if (pha === "mua") veMua(t, dt);
      else veSauThe(luc);
      hat = hat.filter((p) => (p.song -= dt) > 0);
      hat.forEach((p) => {
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        c.globalAlpha = Math.min(1, p.song / 300);
        o(p.x, p.y, p.co, p.mau);
      });
      c.globalAlpha = 1;
      c.restore();

      if (pha === "mua") {
        if (t > tChop) hienThe(0);
      } else if (buoc === 0) {
        const can = lat[i] ? 4 : ds[i].sao;
        if (soSao < can && t > 300 + soSao * CACH) { themSao(); soSao++; }
        if (soSao === can && t > 300 + can * CACH) {
          if (lat[i]) { buoc = 1; mocLat = luc + NGUNG; the.classList.add("rung"); }
          else xongThe();
        }
      } else if (buoc === 1 && luc > mocLat) {
        chopMau = "#fff3c4";
        tChopThe = luc;
        xongThe();
        phat("dot_pha");
      }
      // Chớp sáng khi thẻ hiện ra.
      const p = (luc - tChopThe) / CHOP;
      if (p >= 0 && p < 1) {
        c.globalAlpha = 1 - p;
        c.fillStyle = p < 0.3 ? "#ffffff" : chopMau;
        c.fillRect(0, 0, w, h);
        c.globalAlpha = 1;
      }
      if (dong) khung = requestAnimationFrame(ve);
    };

    const xuLy = (e) => {
      if (e.type === "keydown" && !["Enter", " ", "Escape"].includes(e.key)) return;
      e.preventDefault();
      e.stopPropagation();
      if (e.repeat) return;
      if (e.key === "Escape" || (e.target === boQua)) nhayQua();
      else tiep();
    };
    dong = () => {
      cancelAnimationFrame(khung);
      removeEventListener("keydown", xuLy, true);
      removeEventListener("resize", doCo);
      lop.remove();
      dong = null;
      document.querySelector(".gacha-card .primary, .gacha-muoi input")?.focus();
    };
    lop.addEventListener("click", xuLy);
    addEventListener("keydown", xuLy, true);
    addEventListener("resize", doCo);
    phat("quay");
    khung = requestAnimationFrame(ve);
  };

  // Xem thử với kết quả giả, luôn có 5 sao.
  const thu = (so = 10) => chay({
    ds: Array.from({ length: so }, (_, i) => {
      const sao = i === so - 1 ? 5 : [2, 2, 3, 2, 3, 4][i % 6];
      const he = { 2: ["Kim", "Mộc", "Thổ"], 3: ["Thủy", "Hỏa"], 4: ["Mộc"], 5: ["Lôi"] }[sao];
      return { sao, he, ten: { 2: "Tam linh căn", 3: "Song linh căn", 4: "Đơn linh căn", 5: "Biến dị linh căn" }[sao], he_so: { 2: 0.9, 3: 1, 4: 1.2, 5: 1.5 }[sao] };
    }),
  });

  window.GACHA = { chay, thu };
})();
