// Hiệu ứng hình của trang tu tiên (âm thanh ở am_thanh.js). Thiếu thư viện nào thì bỏ qua phần đó.
(() => {
  const itDong = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Pháo giấy pixel: vẽ vào canvas độ phân giải thấp rồi phóng to bằng CSS, mỗi mảnh là một ô vuông to.
  let lopPhao = null;
  let phao = null;
  const layPhao = () => {
    const rong = Math.ceil(innerWidth / 4);
    const cao = Math.ceil(innerHeight / 4);
    if (!lopPhao) {
      lopPhao = document.createElement("canvas");
      lopPhao.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:20;image-rendering:pixelated";
      document.body.appendChild(lopPhao);
    }
    if (lopPhao.width !== rong || lopPhao.height !== cao) { lopPhao.width = rong; lopPhao.height = cao; }
    return phao || (phao = confetti.create(lopPhao, { resize: false, useWorker: false }));
  };
  const no = (soHat, mau) => {
    if (itDong || !window.confetti) return;
    layPhao()({ particleCount: soHat, spread: 100, origin: { y: 0.55 }, colors: mau, shapes: ["square"], scalar: 0.5, flat: true });
  };

  document.body.addEventListener("htmx:afterSwap", (e) => {
    // Chuyển tab: trang mới trượt nhẹ vào và về đầu trang.
    if (e.detail.requestConfig?.elt?.closest(".tabs")) {
      scrollTo(0, 0);
      if (window.gsap && !itDong) gsap.from(".screen", { x: 24, opacity: 0, duration: 0.3, ease: "steps(4)" });
    }
    const hu = document.querySelector("[data-hieu-ung]")?.dataset.hieuUng;
    if (!hu) return;
    const dong = window.gsap && !itDong;
    if (hu === "hap_thu" || hu === "len_tang") {
      if (dong) gsap.from(".hud-realm", { scale: 1.2, duration: 0.5, ease: "steps(4)" });
      if (hu === "len_tang") no(60, ["#d4a94d", "#2c7a68", "#f1e3b8"]);
    } else if (hu === "dot_pha") {
      no(220, ["#f0c04a", "#fff3c4", "#2c7a68"]);
      if (dong) gsap.from(".figure", { scale: 0.5, duration: 1.0, ease: "steps(8)" });
    } else if (hu === "co_duyen") {
      no(100, ["#f0c04a", "#fff3c4", "#2c7a68"]);
    } else if (hu === "thang_chuc") {
      no(220, ["#f0c04a", "#fff3c4", "#2c7a68"]);
      if (dong) gsap.from(".ban-do .noi.mo", { scale: 0, opacity: 0, duration: 0.7, stagger: 0.12, ease: "steps(6)" });
    } else if (hu.startsWith("ra")) {
      window.GACHA?.chay({ phat: window.AmThanh?.phat, no });
    }
  });
})();

// Ẩn / hiện thanh menu bên trái, nhớ lựa chọn cho lần sau.
(() => {
  const nut = document.getElementById("an-menu");
  const dat = (an) => {
    document.body.classList.toggle("an-menu", an);
    nut.textContent = an ? "Hiện menu" : "Ẩn menu";
    nut.setAttribute("aria-expanded", String(!an));
  };
  try { dat(localStorage.getItem("anMenu") === "1"); } catch (e) {}
  nut.addEventListener("click", () => {
    const an = !document.body.classList.contains("an-menu");
    dat(an);
    try { localStorage.setItem("anMenu", an ? "1" : "0"); } catch (e) {}
  });
})();
