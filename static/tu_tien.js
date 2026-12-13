// Hiệu ứng và âm thanh của trang tu tiên. Thiếu thư viện nào thì bỏ qua phần đó.
(() => {
  const goc = document.body.dataset.amThanh;
  const nho = {
    get() { try { return localStorage.getItem("tat_tieng") === "1"; } catch { return false; } },
    set(v) { try { localStorage.setItem("tat_tieng", v ? "1" : "0"); } catch {} },
  };
  let tat = nho.get();
  const kho = {};
  const phat = (ten) => {
    if (tat || !window.Howl) return;
    kho[ten] = kho[ten] || new Howl({ src: [goc + ten + ".wav"], volume: 0.6 });
    kho[ten].play();
  };

  const nut = document.getElementById("tat-tieng");
  const veNut = () => {
    nut.textContent = "Âm thanh: " + (tat ? "tắt" : "bật");
    nut.setAttribute("aria-pressed", String(tat));
  };
  nut.addEventListener("click", () => {
    tat = !tat;
    nho.set(tat);
    if (window.Howler) Howler.stop();
    veNut();
  });
  veNut();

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
      phat("hap_thu");
      if (dong) gsap.from(".hud-realm", { scale: 1.2, duration: 0.5, ease: "steps(4)" });
      if (hu === "len_tang") no(60, ["#d4a94d", "#2c7a68", "#f1e3b8"]);
    } else if (hu === "dot_pha") {
      phat("dot_pha");
      no(220, ["#f0c04a", "#fff3c4", "#2c7a68"]);
      if (dong) gsap.from(".figure", { scale: 0.5, duration: 1.0, ease: "steps(8)" });
    } else if (hu === "co_duyen") {
      phat("ra_hiem");
      no(100, ["#f0c04a", "#fff3c4", "#2c7a68"]);
    } else if (hu === "thang_chuc") {
      phat("dot_pha");
      no(220, ["#f0c04a", "#fff3c4", "#2c7a68"]);
      if (dong) gsap.from(".ban-do .noi.mo", { scale: 0, opacity: 0, duration: 0.7, stagger: 0.12, ease: "steps(6)" });
    } else if (hu === "mua") {
      phat("mua");
    } else if (hu.startsWith("ra")) {
      const sao = Number(hu.slice(2));
      const hien = () => {
        phat(sao >= 4 ? "ra_hiem" : "ra_thuong");
        if (sao >= 4) no(sao === 5 ? 250 : 120, sao === 5 ? ["#f0c04a", "#fff3c4"] : ["#b887f0", "#e9d8ff"]);
      };
      const the = document.querySelector(".gacha-card");
      if (the && dong) {
        phat("quay");
        gsap.from(the, { rotationY: 360, scale: 0.2, opacity: 0, duration: 1.1, ease: "steps(10)", onComplete: hien });
      } else {
        hien();
      }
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
