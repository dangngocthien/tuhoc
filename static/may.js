// Chuyển cảnh mây: mây hai bên ập vào giữa che kín màn hình, nội dung đổi lúc đó, rồi mây rút về hai bên.
// Áp dụng cho phần tử có data-may (HTMX). Thiếu GSAP, bật "giảm chuyển động" hoặc lỗi gì thì chuyển trang bình thường.
(() => {
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ngau = (a, b) => a + Math.random() * (b - a);
  let lop = null;
  let hen = 0;

  // Một đám mây pixel (hình vẽ ở pixel.js), phóng nguyên số sc.
  const veMay = (sc, bien) => {
    const h = PX.may(bien);
    const img = document.createElement("img");
    img.src = h.src;
    img.alt = "";
    img.style.cssText = `position:absolute;left:0;top:0;width:${h.w * sc}px;height:${h.h * sc}px;image-rendering:pixelated;will-change:transform`;
    return img;
  };

  const taoLop = () => {
    const W = innerWidth;
    const H = innerHeight;
    const el = document.createElement("div");
    el.style.cssText = "position:fixed;inset:0;z-index:99999;overflow:hidden;pointer-events:all";
    const man = document.createElement("div");
    man.style.cssText = "position:absolute;inset:0;background:#eef5f1;opacity:0";
    el.appendChild(man);
    const sc = Math.max(4, Math.round(Math.max(W * 0.8, 380) / PX.MAY_W));
    const rong = PX.MAY_W * sc;
    const cao = PX.MAY_H * sc;
    const hang = Math.max(6, Math.ceil(H / (cao * 0.4)));
    const may = [];
    for (const trai of [true, false]) {
      for (let i = 0; i < hang; i++) {
        const svg = veMay(sc, (i + (trai ? 0 : 2)) % 4);
        el.appendChild(svg);
        const y = Math.round(((i / (hang - 1)) * (H + cao * 0.4) - cao * 0.7 + ngau(-0.06, 0.06) * H) / sc) * sc;
        const tam = trai ? ngau(0.25, 0.45) * W : ngau(0.55, 0.75) * W;
        const dich = tam - rong / 2;
        const bat = trai ? -rong * ngau(1.05, 1.4) : W + rong * ngau(0.05, 0.4);
        gsap.set(svg, { x: bat, y });
        may.push({ svg, bat, dich, sc });
      }
    }
    document.documentElement.appendChild(el);
    return { el, man, may };
  };

  const vao = () => new Promise((xong) => {
    lop = taoLop();
    const tl = gsap.timeline({ onComplete: xong });
    tl.to(lop.man, { opacity: 1, duration: 0.45, ease: "steps(6)" }, 0.4);
    for (const m of lop.may) tl.to(m.svg, { x: m.dich, snap: { x: m.sc }, duration: ngau(0.7, 0.95), ease: "steps(14)" }, ngau(0, 0.15));
    hen = setTimeout(ra, 8000); // lỡ yêu cầu treo thì vẫn gỡ mây
  });

  function ra() {
    if (!lop) return;
    clearTimeout(hen);
    const { el, man, may } = lop;
    lop = null;
    el.style.pointerEvents = "none";
    const tl = gsap.timeline({ onComplete: () => el.remove() });
    tl.to(man, { opacity: 0, duration: 0.35, ease: "steps(5)" }, 0);
    for (const m of may) tl.to(m.svg, { x: m.bat, snap: { x: m.sc }, duration: ngau(0.8, 1.05), ease: "steps(16)" }, ngau(0.05, 0.2));
  }

  // htmx giữ yêu cầu lại tới khi gọi issueRequest: mây che kín xong mới tải và đổi nội dung.
  document.addEventListener("htmx:confirm", (e) => {
    const nut = e.detail.elt;
    if (!nut || !nut.hasAttribute || !nut.hasAttribute("data-may") || lop || itDong || !window.gsap || !window.PX) return;
    e.preventDefault();
    try {
      vao().then(() => e.detail.issueRequest(true));
    } catch (loi) {
      ra();
      e.detail.issueRequest(true);
    }
  });
  document.addEventListener("htmx:afterSettle", () => { if (lop) ra(); });
  for (const ten of ["htmx:responseError", "htmx:sendError", "htmx:swapError", "htmx:targetError"]) {
    document.addEventListener(ten, () => { if (lop) ra(); });
  }
})();
