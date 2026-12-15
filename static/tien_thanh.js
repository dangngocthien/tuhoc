/* Tiên Thành: dân phố đi lại, tiểu thương, mèo, chim. Dải khung ngang ở static/hinh/tien_thanh/dai/ (tạo bằng xu_ly_hinh.py dai). */
(function () {
  var DAN = [["dan_1", 8], ["dan_2", 8], ["dan_3", 8], ["dan_4", 7], ["dan_5", 8], ["dan_6", 8], ["dan_7", 8], ["dan_8", 8]];
  var LOI = {
    dan_1: ["Buôn bán phát tài!", "Giá này là giá hữu nghị."],
    dan_2: ["Đạo tâm vững mới đi xa.", "Công pháp hợp mệnh mới quý."],
    dan_3: ["Pháp bảo nào hợp ta nhỉ?", "Sắp đột phá rồi."],
    dan_4: ["Kiếm tốt cần chủ tốt.", "Ai dám tỉ thí?"],
    dan_5: ["Cho xin chén rượu...", "Cơ duyên khó cầu."],
    dan_6: ["Kẹo hồ lô ngon quá!", "Sư phụ ơi, chờ con!"],
    dan_7: ["Rau tươi đây!", "Gánh nặng quá..."],
    dan_8: ["Hôm nay thành đông thật.", "Mua ít đan dược."]
  };
  var BAN = {
    thuong_tang_thu: ["Sách quý đây, mời xem!", "Công pháp mới về!"],
    thuong_lo_ren: ["Kiếm mới ra lò!", "Pháp bảo tốt đây!"],
    thuong_tran_su: ["Trận pháp bền chắc!", "Xem một quẻ không?"]
  };
  var FPS_DI = 10, FPS_DUNG = 5, FPS_BAN = 6, FPS_CHIM = 18;
  var cache = {};

  function ngau(a, b) { return a + Math.random() * (b - a); }
  function chon(m) { return m[Math.floor(Math.random() * m.length)]; }

  function nap(base, ten, n, cb) {
    var k = ten + n;
    if (cache[k]) { cb(cache[k]); return; }
    var im = new Image();
    im.onload = function () { cache[k] = { url: im.src, n: n, ty: im.naturalWidth / n / im.naturalHeight }; cb(cache[k]); };
    im.src = base + ten + ".png";
  }
  function ve(e, s) {
    e.style.backgroundImage = 'url("' + s.url + '")';
    e.style.backgroundSize = s.n * 100 + "% 100%";
    e.style.aspectRatio = String(s.ty);
  }
  function khung(e, n, k) { e.style.backgroundPositionX = n > 1 ? (k / (n - 1)) * 100 + "%" : "0%"; }
  function noi(cha, chu, giay, lat, ben) {
    var b = document.createElement("div");
    b.className = "tt-noi" + (ben ? " ben" : "");
    b.textContent = chu;
    if (!ben) b.style.transform = "translateX(-50%) scaleX(" + (lat || 1) + ")";
    cha.appendChild(b);
    setTimeout(function () { b.remove(); }, giay * 1000);
  }

  function chay(st) {
    var base = st.dataset.hinh, lop = st.querySelector(".tt-lop");
    var it = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    var ban = [], vat = [], cho = {}, han = { dan: 0, meo: ngau(8, 16), chim: ngau(4, 9) }, dem = { dan: 0, meo: 0 };

    st.querySelectorAll(".tt-thuong").forEach(function (e) {
      var ten = e.dataset.sp, n = +e.dataset.n;
      nap(base, ten, n, function (s) {
        ve(e, s); khung(e, n, 0);
        if (!it) ban.push({ e: e, n: n, t: ngau(0, 1), ten: ten, noi: ngau(2, 6) });
      });
    });
    if (it) return;

    function them(o) {
      var e = document.createElement("div");
      e.className = "tt-sp";
      e.style.height = o.cao + "%";
      lop.appendChild(e);
      o.e = e; o.t = 0; o.k = 0;
      ve(e, o.di);
      vat.push(o);
      dat(o);
      return o;
    }
    function dat(o) {
      o.e.style.left = o.x + "%";
      o.e.style.bottom = 100 - o.y + "%";
      o.e.style.zIndex = Math.round(o.y * 10);
      o.e.style.transform = "translateX(-50%) scaleX(" + o.lat + ")";
    }
    function doi(o, s) { ve(o.e, s); o.cur = s; o.t = 0; }

    function sinhDan(rai) {
      var dung = vat.map(function (v) { return v.ten; }).concat(Object.keys(cho)), ds = DAN.filter(function (x) { return dung.indexOf(x[0]) < 0; });
      if (!ds.length) return;
      var d = chon(ds), y = ngau(87, 98), huong = Math.random() < 0.5 ? 1 : -1;
      cho[d[0]] = 1;
      nap(base, d[0] + "_di", d[1], function (di) {
        nap(base, d[0] + "_dung", 4, function (dg) {
          var o = them({ loai: "dan", ten: d[0], di: di, dung: dg, x: rai ? ngau(8, 92) : huong > 0 ? -8 : 108, y: y, cao: 22 + (y - 87) * 0.8,
            vx: huong * ngau(4.5, 8), lat: huong, trang: "di", cho: !rai && Math.random() < 0.6 ? ngau(20, 80) : -1 });
          o.cur = di;
          delete cho[d[0]];
        });
      });
    }
    function sinhMeo() {
      var y = ngau(91, 97), huong = Math.random() < 0.5 ? 1 : -1;
      nap(base, "meo_di", 8, function (di) {
        nap(base, "meo_ngoi", 4, function (ng) {
          var o = them({ loai: "meo", di: di, dung: ng, x: huong > 0 ? -6 : 106, y: y, cao: (22 + (y - 87) * 0.8) * 0.3,
            vx: huong * ngau(9, 13), lat: huong, trang: "di", cho: Math.random() < 0.5 ? ngau(25, 75) : -1 });
          o.cur = di;
        });
      });
    }
    function sinhChim() {
      var huong = Math.random() < 0.5 ? 1 : -1;
      nap(base, "chim", 16, function (s) {
        var o = them({ loai: "chim", di: s, x: huong > 0 ? -5 : 105, y: ngau(12, 40), cao: ngau(5, 7), vx: huong * ngau(13, 20), lat: huong, trang: "bay", goc: ngau(0, 6), bien: ngau(1, 3) });
        o.cur = s; o.y0 = o.y;
      });
    }

    for (var i = 0; i < 6; i++) { sinhDan(true); }

    var truoc = 0;
    function buoc(ts) {
      if (!document.body.contains(st)) return;
      var dt = Math.min(0.1, truoc ? (ts - truoc) / 1000 : 0.016);
      truoc = ts;
      ban.forEach(function (b) {
        b.t += dt;
        khung(b.e, b.n, Math.floor(b.t * FPS_BAN) % b.n);
        b.noi -= dt;
        if (b.noi < 0) { b.noi = ngau(7, 14); noi(b.e, chon(BAN[b.ten]), 3.2, 1, true); }
      });
      for (var j = vat.length - 1; j >= 0; j--) {
        var o = vat[j];
        o.t += dt;
        if (o.trang === "bay") {
          o.x += o.vx * dt;
          o.y = o.y0 + Math.sin(o.t * o.bien + o.goc) * 3;
          khung(o.e, o.di.n, Math.floor(o.t * FPS_CHIM) % o.di.n);
        } else if (o.trang === "di") {
          o.x += o.vx * dt;
          khung(o.e, o.di.n, Math.floor(o.t * (o.loai === "meo" ? FPS_DI + 3 : FPS_DI)) % o.di.n);
          if (o.cho >= 0 && (o.vx > 0 ? o.x >= o.cho : o.x <= o.cho)) {
            o.trang = "dung"; o.cho = -1; o.xong = ngau(3, 6);
            doi(o, o.dung);
            if (o.loai === "dan" && Math.random() < 0.8) noi(o.e, chon(LOI[o.ten]), Math.min(o.xong, 4), o.lat);
          }
        } else if (o.trang === "dung") {
          khung(o.e, o.dung.n, Math.floor(o.t * FPS_DUNG) % o.dung.n);
          if (o.t >= o.xong) { o.trang = "di"; doi(o, o.di); }
        }
        dat(o);
        if (o.x < -12 || o.x > 112) { o.e.remove(); vat.splice(j, 1); if (dem[o.loai] !== undefined) dem[o.loai]--; }
      }
      var so = vat.filter(function (o) { return o.loai === "dan"; }).length;
      han.dan -= dt; han.meo -= dt; han.chim -= dt;
      if (so < 7 && han.dan <= 0) { han.dan = ngau(0.8, 2.5); sinhDan(); }
      if (han.meo <= 0 && !vat.some(function (o) { return o.loai === "meo"; })) { han.meo = ngau(18, 36); sinhMeo(); }
      if (han.chim <= 0) { han.chim = ngau(8, 18); sinhChim(); if (Math.random() < 0.3) { sinhChim(); } }
      requestAnimationFrame(buoc);
    }
    requestAnimationFrame(buoc);
  }

  function khoiDong() {
    var st = document.querySelector(".tt-stage");
    if (!st || st.dataset.chay) return;
    st.dataset.chay = "1";
    chay(st);
  }
  khoiDong();
  document.addEventListener("htmx:afterSettle", khoiDong);
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var d = document.querySelector("#tt-popup .tt-dong");
    if (d) d.click();
  });
  document.addEventListener("click", function (e) {
    var p = document.getElementById("tt-popup");
    var d = p && p.querySelector(".tt-dong");
    if (d && e.target === p) d.click();
  });
})();
