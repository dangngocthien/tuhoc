// Chuyển cảnh mây: mây hai bên ập vào giữa che kín màn hình, nội dung đổi lúc đó, rồi mây rút về hai bên.
// Áp dụng cho phần tử có data-may (HTMX). Thiếu GSAP, bật "giảm chuyển động" hoặc lỗi gì thì chuyển trang bình thường.
(() => {
  const NS = "http://www.w3.org/2000/svg";
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ngau = (a, b) => a + Math.random() * (b - a);
  let lop = null;
  let hen = 0;

  // Một đám mây: nhiều vòng tròn trắng chồng nhau, nhòe nhẹ.
  const veMay = (rong, cao) => {
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 400 200");
    svg.setAttribute("width", rong);
    svg.setAttribute("height", cao);
    const vong = [[70, 135, 55], [140, 100, 72], [225, 88, 80], [300, 112, 66], [345, 142, 48], [200, 145, 66], [115, 150, 52], [270, 150, 58]];
    for (const [cx, cy, r] of vong) {
      const c = document.createElementNS(NS, "circle");
      c.setAttribute("cx", cx);
      c.setAttribute("cy", cy);
      c.setAttribute("r", r);
      c.setAttribute("fill", Math.random() < 0.5 ? "#ffffff" : "#f1f6f4");
      svg.appendChild(c);
    }
    svg.style.cssText = "position:absolute;left:0;top:0;will-change:transform;filter:blur(3px)";
    return svg;
  };

  const taoLop = () => {
    const W = innerWidth;
    const H = innerHeight;
    const el = document.createElement("div");
    el.style.cssText = "position:fixed;inset:0;z-index:99999;overflow:hidden;pointer-events:all";
    const man = document.createElement("div");
    man.style.cssText = "position:absolute;inset:0;background:#eef5f1;opacity:0";
    el.appendChild(man);
    const rong = Math.max(W * 0.8, 380);
    const cao = rong / 2;
    const hang = Math.max(6, Math.ceil(H / (cao * 0.4)));
    const may = [];
    for (const trai of [true, false]) {
      for (let i = 0; i < hang; i++) {
        const svg = veMay(rong, cao);
        el.appendChild(svg);
        const y = (i / (hang - 1)) * (H + cao * 0.4) - cao * 0.7 + ngau(-0.06, 0.06) * H;
        const tam = trai ? ngau(0.25, 0.45) * W : ngau(0.55, 0.75) * W;
        const dich = tam - rong / 2;
        const bat = trai ? -rong * ngau(1.05, 1.4) : W + rong * ngau(0.05, 0.4);
        gsap.set(svg, { x: bat, y });
        may.push({ svg, bat, dich });
      }
    }
    document.documentElement.appendChild(el);
    return { el, man, may };
  };

  const vao = () => new Promise((xong) => {
    lop = taoLop();
    const tl = gsap.timeline({ onComplete: xong });
    tl.to(lop.man, { opacity: 1, duration: 0.45, ease: "power1.in" }, 0.4);
    for (const m of lop.may) tl.to(m.svg, { x: m.dich, duration: ngau(0.7, 0.95), ease: "power2.in" }, ngau(0, 0.15));
    hen = setTimeout(ra, 8000); // lỡ yêu cầu treo thì vẫn gỡ mây
  });

  function ra() {
    if (!lop) return;
    clearTimeout(hen);
    const { el, man, may } = lop;
    lop = null;
    el.style.pointerEvents = "none";
    const tl = gsap.timeline({ onComplete: () => el.remove() });
    tl.to(man, { opacity: 0, duration: 0.35, ease: "power1.out" }, 0);
    for (const m of may) tl.to(m.svg, { x: m.bat, duration: ngau(0.8, 1.05), ease: "power2.inOut" }, ngau(0.05, 0.2));
  }

  // htmx giữ yêu cầu lại tới khi gọi issueRequest: mây che kín xong mới tải và đổi nội dung.
  document.addEventListener("htmx:confirm", (e) => {
    const nut = e.detail.elt;
    if (!nut || !nut.hasAttribute || !nut.hasAttribute("data-may") || lop || itDong || !window.gsap) return;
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
