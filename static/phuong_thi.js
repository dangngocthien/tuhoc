/* Phường Thị Chân Núi: dân làng đi lại. Khác Tiên Thành: đi chéo theo bậc đá lên xuống núi, ghé gian rồi đi tiếp, gà đi quanh; đổi màu theo giờ thật.
   Dải khung ngang ở static/hinh/phuong_thi/dai/ (cắt từ bảng nền magenta). Tọa độ % theo ảnh static/hinh/canh/phuong_thi.webp. */
(function () {
  var LOAI = {
    di_tu: { n: 8, cao: 20, fps: 9, loi: ["Linh khí chân núi loãng quá.", "Sắp tới kỳ khảo hạch rồi.", "Cống hiến còn thiếu nhiều..."] },
    tap_dich: { n: 8, cao: 17.8, fps: 8, loi: ["Gánh nước cho Nội môn.", "Nặng quá, nghỉ chút.", "Lương tháng này ít thật."] },
    thuong_lai: { n: 4, cao: 17.6, fps: 6, loi: ["Hàng từ Tiên Thành về!", "Con la này lì lắm."] },
    ga: { n: 8, cao: 6.5, fps: 8, loi: [] }
  };
  var GIAN = [{ x: 22, y: 89 }, { x: 49, y: 85 }, { x: 84, y: 87 }];  // chỗ đứng trước ba gian
  var BAC = [[68, 77], [74, 59], [71, 46], [65, 38]];                  // bậc đá, từ chân núi lên
  var cache = {};

  function ngau(a, b) { return a + Math.random() * (b - a); }
  function chon(m) { return m[Math.floor(Math.random() * m.length)]; }
  function kep(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function ty(y) { return 0.38 + 0.62 * kep((y - 36) / 54, 0, 1.1); }   // xa nhỏ, gần to

  function nap(base, ten, cb) {
    if (cache[ten]) { cb(cache[ten]); return; }
    var im = new Image(), n = LOAI[ten].n;
    im.onload = function () { cache[ten] = { url: im.src, n: n, ty: im.naturalWidth / n / im.naturalHeight }; cb(cache[ten]); };
    im.src = base + ten + ".png";
  }
  function ve(e, s) {
    e.style.backgroundImage = 'url("' + s.url + '")';
    e.style.backgroundSize = s.n * 100 + "% 100%";
    e.style.aspectRatio = String(s.ty);
  }
  function khung(e, n, k) { e.style.backgroundPositionX = n > 1 ? (k / (n - 1)) * 100 + "%" : "0%"; }
  function noi(cha, chu, giay, lat) {
    var b = document.createElement("div");
    b.className = "tt-noi";
    b.textContent = chu;
    b.style.transform = "translateX(-50%) scaleX(" + (lat || 1) + ")";
    cha.appendChild(b);
    setTimeout(function () { b.remove(); }, giay * 1000);
  }

  function gioHienTai() {
    var d = new Date(), g = d.getHours() + d.getMinutes() / 60;
    return g < 5 || g >= 18.5 ? "gio-toi" : g < 9 ? "gio-sang" : g < 16 ? "gio-ngay" : "gio-chieu";
  }

  function chay(st) {
    st.classList.add(gioHienTai());
    var it = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (it) return;
    var base = st.dataset.hinh, lop = st.querySelector(".pt-lop"), vat = [], han = { dan: 0, ga: 0 };

    function them(ten, pts, vtoc, tuoi) {
      nap(base, ten, function (s) {
        var e = document.createElement("div");
        e.className = "pt-sp";
        e.style.opacity = "0";
        lop.appendChild(e);
        ve(e, s);
        var o = { ten: ten, e: e, s: s, pts: pts, i: 1, x: pts[0].x, y: pts[0].y, v: vtoc, t: ngau(0, 1), lat: 1, dung: 0, tuoi: tuoi || 0 };
        vat.push(o);
        dat(o);
      });
    }
    function dat(o) {
      var k = ty(o.y);
      o.e.style.height = LOAI[o.ten].cao * k + "%";
      o.e.style.left = o.x + "%";
      o.e.style.bottom = 100 - o.y + "%";
      o.e.style.zIndex = Math.round(o.y * 10);
      o.e.style.transform = "translateX(-50%) scaleX(" + o.lat + ")";
    }

    // Người đi ngang qua con đường, có thể ghé một gian.
    function duongNgang(ten) {
      var huong = Math.random() < 0.5 ? 1 : -1, y = ngau(85, 93), pts = [{ x: huong > 0 ? -8 : 108, y: y }];
      if (Math.random() < 0.6) {
        var g = chon(GIAN);
        pts.push({ x: g.x + ngau(-3, 3), y: g.y + ngau(-1, 2), dung: ngau(2.5, 4.5), noi: true });
      }
      pts.push({ x: huong > 0 ? 108 : -8, y: y });
      them(ten, pts, ngau(4.5, 7));
    }
    // Người lên hoặc xuống núi theo bậc đá, mờ dần ở khúc quanh sau đá.
    function bacDa(ten) {
      var len = Math.random() < 0.5, y = ngau(86, 92), A = BAC[0], pts;
      if (len) {
        var tu = Math.random() < 0.5 ? -8 : 108;
        pts = [{ x: tu, y: y }, { x: A[0], y: A[1] + 6 }];
        BAC.forEach(function (p) { pts.push({ x: p[0], y: p[1] }); });
        pts[pts.length - 1].mo = true;
      } else {
        pts = [];
        BAC.slice().reverse().forEach(function (p) { pts.push({ x: p[0], y: p[1] }); });
        pts[0].mo = true;
        pts.push({ x: A[0], y: A[1] + 6 });
        pts.push({ x: Math.random() < 0.5 ? -8 : 108, y: y });
      }
      them(ten, pts, ngau(3.5, 5.5));
    }
    function sinhGa() {
      var x = ngau(14, 90), y = ngau(91, 97), pts = [{ x: x, y: y }];
      for (var k = 0; k < 4; k++) { x = kep(x + ngau(-14, 14), 8, 92); pts.push({ x: x, y: y + ngau(-1.2, 1.2), dung: ngau(1.5, 5) }); }
      pts.push({ x: x + (Math.random() < 0.5 ? -130 : 130), y: y });
      them("ga", pts, ngau(3, 5));
    }

    for (var i = 0; i < 3; i++) { duongNgang(i % 2 ? "di_tu" : "tap_dich"); }
    bacDa("di_tu");
    sinhGa();
    sinhGa();

    var truoc = 0;
    function buoc(ts) {
      if (!document.body.contains(st)) return;
      var dt = Math.min(0.1, truoc ? (ts - truoc) / 1000 : 0.016);
      truoc = ts;
      for (var j = vat.length - 1; j >= 0; j--) {
        var o = vat[j], cfg = LOAI[o.ten];
        o.t += dt;
        if (o.dung > 0) {
          o.dung -= dt;
          khung(o.e, cfg.n, 0);
          if (o.dung <= 0) o.i++;
        } else {
          var p = o.pts[o.i];
          if (!p) { o.e.remove(); vat.splice(j, 1); continue; }
          var dx = p.x - o.x, dy = p.y - o.y, d = Math.sqrt(dx * dx + dy * dy), b = o.v * dt * (0.4 + 0.6 * ty(o.y));
          if (Math.abs(dx) > 0.2) o.lat = dx > 0 ? 1 : -1;
          if (d <= b) {
            o.x = p.x; o.y = p.y;
            if (p.dung) {
              o.dung = p.dung;
              if (p.noi && cfg.loi.length && Math.random() < 0.85) noi(o.e, chon(cfg.loi), Math.min(p.dung, 4), o.lat);
              p.dung = 0; o.i--;
            }
            o.i++;
          } else { o.x += dx / d * b; o.y += dy / d * b; }
          khung(o.e, cfg.n, Math.floor(o.t * cfg.fps) % cfg.n);
          var mo = 1;
          if (o.tuoi < 1) { o.tuoi += dt * 2; mo = Math.min(mo, o.tuoi); }
          o.pts.forEach(function (pp) { if (pp.mo) { var dd = Math.abs(o.x - pp.x) + Math.abs(o.y - pp.y); mo = Math.min(mo, kep(dd / 5, 0, 1)); } });
          o.e.style.opacity = String(mo);
        }
        dat(o);
      }
      han.dan -= dt; han.ga -= dt;
      var so = vat.filter(function (o) { return o.ten !== "ga"; }).length, soGa = vat.length - so;
      if (so < 6 && han.dan <= 0) {
        han.dan = ngau(3, 7);
        var r = Math.random();
        if (r < 0.28) bacDa(Math.random() < 0.5 ? "di_tu" : "tap_dich");
        else if (r < 0.5) duongNgang("thuong_lai");
        else duongNgang(Math.random() < 0.5 ? "di_tu" : "tap_dich");
      }
      if (soGa < 2 && han.ga <= 0) { han.ga = ngau(6, 14); sinhGa(); }
      requestAnimationFrame(buoc);
    }
    requestAnimationFrame(buoc);
  }

  function khoiDong() {
    var st = document.querySelector(".pt-stage");
    if (!st || st.dataset.chay) return;
    st.dataset.chay = "1";
    chay(st);
  }
  khoiDong();
  document.addEventListener("htmx:afterSettle", khoiDong);
})();
