// Chuyển cảnh bằng lá bay giữa trang học và trang tu tiên. Không cần thư viện.
// Thiếu tính năng, bật "giảm chuyển động" hoặc lỗi gì thì chuyển trang bình thường.
(() => {
  const KHOA = "chuyen_canh";
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const chayDuoc = !itDong && typeof Element.prototype.animate === "function" && !!window.PX;

  const nho = {
    get() { try { return sessionStorage.getItem(KHOA) || ""; } catch { return ""; } },
    set(v) { try { sessionStorage.setItem(KHOA, v); } catch {} },
  };
  const ngau = (a, b) => a + Math.random() * (b - a);

  const taoLop = (doDuc) => {
    const lop = document.createElement("div");
    lop.id = "lop-chuyen-canh";
    lop.style.cssText = "position:fixed;inset:0;z-index:99999;pointer-events:none;overflow:hidden";
    const man = document.createElement("div");
    man.style.cssText = "position:absolute;inset:0;background:#e8f2ec;opacity:" + doDuc;
    lop.appendChild(man);
    document.documentElement.appendChild(lop);
    return { lop, man };
  };

  // Lá pixel (hình vẽ ở pixel.js), phóng nguyên số, bay theo bước ~12 khung/giây, chỉ xoay bội 90 độ và lật ngang
  // nên mọi điểm ảnh luôn vuông vức. Lá lớn thêm sau nên nằm trên cùng.
  const KHUNG = 12;
  const chonCo = (he) => {
    const r = Math.random();
    if (r < 0.5) return Math.max(2, Math.round(ngau(3, 6) * he));
    if (r < 0.82) return Math.max(3, Math.round(ngau(8, 13) * he));
    return Math.max(6, Math.round(ngau(16, 24) * he));
  };

  // huong "vao" bay sang phải, "ve" sang trái.
  // taiDich: true thì lá dừng rải khắp màn hình (để che kín), false thì bay khỏi màn hình.
  const bayLa = (lop, huong, taiDich, thoiGian) => {
    const rong = innerWidth;
    const cao = innerHeight;
    const dau = huong === "ve" ? -1 : 1;
    const he = Math.max(0.7, Math.min(1.5, rong / 1100));
    const so = Math.max(90, Math.min(190, Math.round((rong * cao) / 5500)));
    const co = [];
    for (let i = 0; i < so; i++) co.push(chonCo(he));
    co.sort((a, b) => a - b);
    for (const tl of co) {
      const mau = Math.floor(Math.random() * PX.soMauLa);
      const hinh = PX.la(mau, Math.random() < 0.5 ? 0 : 1);
      const dai = hinh.w * tl;
      const el = document.createElement("img");
      el.src = hinh.src;
      el.alt = "";
      el.style.cssText = `position:absolute;left:0;top:0;width:${dai}px;height:${hinh.h * tl}px;image-rendering:pixelated;will-change:transform`;
      lop.appendChild(el);

      const gan = (v) => Math.round(v / tl) * tl;
      const toX = (u) => (dau > 0 ? u : rong - u - dai);
      const u0 = taiDich ? -dai * 1.3 - ngau(0, 0.3) * rong : ngau(-0.1, 0.95) * rong;
      const u1 = taiDich ? ngau(0.0, 1.05) * rong : rong + dai * 1.5;
      const y0 = ngau(-0.1, 1.05) * cao;
      const bien = ngau(0.03, 0.14) * cao;
      const tanSo = ngau(0.8, 2.2);
      const pha = ngau(0, 6.28);
      const goc0 = ngau(0, 360);
      const xoay = (Math.random() < 0.5 ? -1 : 1) * ngau(90, 360);
      const tgian = thoiGian * ngau(0.8, 1.15);
      const B = Math.max(6, Math.round((tgian / 1000) * KHUNG));
      const khung = [];
      for (let k = 0; k <= B; k++) {
        const t = k / B;
        const e = taiDich ? 1 - (1 - t) * (1 - t) : t * t;
        const x = gan(toX(u0 + (u1 - u0) * e));
        const y = gan(y0 + bien * Math.sin(pha + e * tanSo * 6.28) + 0.12 * cao * e);
        const goc = Math.floor((goc0 + xoay * e) / 90) * 90;
        const lat = Math.sin(pha + e * 4) > 0 ? -1 : 1;
        khung.push({ transform: `translate(${x}px, ${y}px) rotate(${goc}deg) scaleX(${lat})`, offset: t, easing: "steps(1, end)" });
      }
      el.animate(khung, { duration: tgian, delay: ngau(0, 320), easing: "linear", fill: "forwards" });
    }
  };

  let dangChay = false;
  const ra = (huong, dich) => {
    if (!chayDuoc || dangChay) { location.href = dich; return; }
    dangChay = true;
    try {
      nho.set(huong);
      const { lop, man } = taoLop(0);
      man.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 850, easing: "steps(6, end)", fill: "forwards" });
      bayLa(lop, huong, true, 800);
    } catch {
      nho.set("");
    }
    setTimeout(() => { location.href = dich; }, 1000);
  };

  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest("a[data-chuyen-canh]");
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    ra(a.dataset.chuyenCanh, a.href);
  });

  // Trang mới: lá bay nốt, màn che mờ dần. Chạy ngay khi tải để không bị nháy trang trước khi che.
  const huong = nho.get();
  nho.set("");
  if (huong && chayDuoc) {
    try {
      const { lop, man } = taoLop(1);
      man.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 800, delay: 250, easing: "steps(6, end)", fill: "forwards" });
      bayLa(lop, huong, false, 950);
      setTimeout(() => lop.remove(), 1700);
    } catch {}
  }

  // Quay lại bằng nút Back của trình duyệt: bỏ lớp phủ còn sót ở trang được giữ trong bộ nhớ đệm.
  addEventListener("pageshow", (e) => {
    if (!e.persisted) return;
    dangChay = false;
    const lop = document.getElementById("lop-chuyen-canh");
    if (lop) lop.remove();
  });
})();
