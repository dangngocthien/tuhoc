// Chuyển cảnh bằng lá bay giữa trang học và trang tu tiên. Không cần thư viện.
// Thiếu tính năng, bật "giảm chuyển động" hoặc lỗi gì thì chuyển trang bình thường.
(() => {
  const KHOA = "chuyen_canh";
  const NS = "http://www.w3.org/2000/svg";
  const MAU = ["#3fae5a", "#2f8f4a", "#5cc27a", "#4aa564", "#b8c94a", "#d9e5a0", "#e3c25a"];
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const chayDuoc = !itDong && typeof Element.prototype.animate === "function";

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

  // Lá bản rộng (không phải que): hai nửa sáng tối, gân giữa. Dài và rộng đặt riêng nên mỗi lá một dáng.
  const veLa = (dai, rong, mau) => {
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 100 40");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("width", dai);
    svg.setAttribute("height", rong);
    const them = (d, thuocTinh) => {
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", d);
      for (const k in thuocTinh) p.setAttribute(k, thuocTinh[k]);
      svg.appendChild(p);
    };
    them("M0 20C22 -3 72 -4 100 20C72 44 22 43 0 20Z", { fill: mau });
    them("M0 20C22 -3 72 -4 100 20Z", { fill: "#fff", "fill-opacity": "0.2" });
    them("M2 20H92", { stroke: "#1d5c34", "stroke-opacity": "0.4", "stroke-width": "1.2", fill: "none" });
    return svg;
  };

  // Cỡ lá: nhỏ, vừa, lớn (lớn ở lớp trên cùng, hơi nhòe cho có chiều sâu).
  const chonCo = (he) => {
    const r = Math.random();
    if (r < 0.5) return ngau(70, 130) * he;
    if (r < 0.82) return ngau(150, 280) * he;
    return ngau(320, 560) * he;
  };

  // Mỗi lá bay từ u0 đến u1 (tính theo chiều bay, 0 là mép bắt đầu). Có lắc ngang, xoay nhiều vòng và lật nghiêng
  // nên lá hiện ra đủ góc độ. huong "vao" bay sang phải, "ve" sang trái.
  // taiDich: true thì lá dừng rải khắp màn hình (để che kín), false thì bay khỏi màn hình.
  const bayLa = (lop, huong, taiDich, thoiGian) => {
    const rong = innerWidth;
    const cao = innerHeight;
    const dau = huong === "ve" ? -1 : 1;
    const he = Math.max(0.7, Math.min(1.6, rong / 1100));
    const so = Math.max(110, Math.min(230, Math.round((rong * cao) / 4500)));
    const la = [];
    for (let i = 0; i < so; i++) la.push(chonCo(he));
    la.sort((a, b) => a - b); // lá lớn được thêm sau nên nằm trên cùng
    for (const dai of la) {
      const lon = dai > 300 * he;
      const be = dai < 140 * he;
      const mo = lon || (be && Math.random() < 0.2);
      const el = veLa(dai, dai * ngau(0.34, 0.5), MAU[Math.floor(Math.random() * MAU.length)]);
      el.style.cssText =
        "position:absolute;left:0;top:0;will-change:transform;" +
        (lon ? "opacity:.93;filter:blur(3px);" : mo ? "opacity:.7;filter:blur(1.5px);" : "");
      lop.appendChild(el);

      const toX = (u) => (dau > 0 ? u : rong - u - dai);
      const u0 = taiDich ? -dai * 1.3 - ngau(0, 0.3) * rong : ngau(-0.1, 0.95) * rong;
      const u1 = taiDich ? ngau(0.0, 1.05) * rong : rong + dai * 1.5;
      const y0 = ngau(-0.1, 1.05) * cao;
      const bien = ngau(0.03, 0.14) * cao;
      const tanSo = ngau(0.8, 2.2);
      const pha = ngau(0, 6.28);
      const huongBay = (dau > 0 ? 0 : 180) + dau * ngau(-10, 40);
      const goc0 = Math.random() < 0.6 ? huongBay + ngau(-50, 50) : ngau(0, 360);
      const xoay = (Math.random() < 0.5 ? -1 : 1) * ngau(90, 360);
      const lat = ngau(-90, 90);
      const khung = [];
      const B = 7;
      for (let k = 0; k <= B; k++) {
        const t = k / B;
        const x = toX(u0 + (u1 - u0) * t);
        const y = y0 + bien * Math.sin(pha + t * tanSo * 6.28) + 0.12 * cao * t;
        khung.push({
          transform: `translate(${x}px, ${y}px) rotate(${goc0 + xoay * t}deg) rotateX(${lat * Math.sin(pha + t * 5)}deg)`,
          offset: t,
        });
      }
      el.animate(khung, {
        duration: thoiGian * ngau(0.8, 1.15),
        delay: ngau(0, 320),
        easing: taiDich ? "cubic-bezier(.2,.7,.3,1)" : "cubic-bezier(.5,0,.9,.6)",
        fill: "forwards",
      });
    }
  };

  let dangChay = false;
  const ra = (huong, dich) => {
    if (!chayDuoc || dangChay) { location.href = dich; return; }
    dangChay = true;
    try {
      nho.set(huong);
      const { lop, man } = taoLop(0);
      man.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 850, easing: "ease-in", fill: "forwards" });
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
      man.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 800, delay: 250, easing: "ease-out", fill: "forwards" });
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
