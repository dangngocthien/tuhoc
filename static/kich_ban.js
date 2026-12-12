// Popup kịch bản dùng chung (khảo hạch, bí cảnh). Dữ liệu từ /kich-ban/<id> (JSON).
// Trang có #kich-ban-cho[data-id] thì mở popup; đi dở thì tải lại trang vẫn mở lại đúng nút.
(() => {
  const TIEU_DE = {
    dai_thanh_cong: "Đại thành công", thanh_cong: "Thành công", hoa: "Hòa vốn", that_bai: "Thất bại",
    dat_top: "Đứng đầu khảo hạch", dat: "Đạt khảo hạch", truot: "Trượt khảo hạch",
  };
  let nen = null;

  const tao = (the, lop, chu) => {
    const e = document.createElement(the);
    if (lop) e.className = lop;
    if (chu !== undefined) e.textContent = chu;
    return e;
  };

  async function goi(url, body) {
    const r = await fetch(url, body ? { method: "POST", body } : undefined);
    if (!r.ok) throw new Error(String(r.status));
    return r.json();
  }

  function dong() {
    nen?.remove();
    nen = null;
    document.body.style.overflow = "";
    const duong = location.pathname + location.search;
    if (window.htmx) htmx.ajax("GET", duong, { target: "#main", swap: "innerHTML" });
    else location.reload();
  }

  function ve(d, id) {
    const hop = tao("div", "hop kb-hop");
    hop.setAttribute("role", "dialog");
    hop.setAttribute("aria-modal", "true");
    hop.setAttribute("aria-label", d.ten);
    hop.append(tao("h2", "", d.ten));
    d.loi_ke.forEach((t) => hop.append(tao("p", "dong-ke", t)));
    if (d.xong && TIEU_DE[d.ket_qua]) hop.append(tao("p", "kb-ket", TIEU_DE[d.ket_qua]));
    if (d.thay_doi.length) {
      const doi = tao("div", "kb-doi");
      d.thay_doi.forEach((t) => doi.append(tao("span", "chip", t)));
      hop.append(doi);
    }
    const lc = tao("div", "kb-lc");
    if (d.xong) {
      const nut = tao("button", "primary", "Đóng");
      nut.type = "button";
      nut.addEventListener("click", dong);
      lc.append(nut);
    }
    d.lua_chon.forEach((c) => {
      const nut = tao("button", "primary", c.nhan);
      nut.type = "button";
      nut.addEventListener("click", () => chon(id, c.ma, lc));
      lc.append(nut);
    });
    hop.append(lc);
    nen.replaceChildren(hop);
    hop.scrollTop = 0;
    lc.querySelector("button")?.focus();
  }

  function loi(id) {
    const hop = tao("div", "hop kb-hop");
    hop.append(tao("p", "dong-ke", "Không tải được kịch bản. Hãy kiểm tra lại máy chủ."));
    const nut = tao("button", "primary", "Thử lại");
    nut.type = "button";
    nut.addEventListener("click", () => tai(id));
    hop.append(nut);
    nen.replaceChildren(hop);
  }

  async function tai(id, url, body) {
    try {
      ve(await goi(url || `/kich-ban/${id}`, body), id);
    } catch {
      loi(id);
    }
  }

  function chon(id, ma, khung) {
    khung.querySelectorAll("button").forEach((b) => (b.disabled = true));  // chống bấm đúp
    const f = new FormData();
    f.append("chon", ma);
    tai(id, `/kich-ban/${id}/chon`, f);
  }

  function mo(id) {
    nen = tao("div", "hop-nen kb-nen");
    document.body.append(nen);
    document.body.style.overflow = "hidden";
    tai(id);
  }

  function kiem() {
    const id = document.querySelector("#kich-ban-cho")?.dataset.id;
    if (id && !nen) mo(id);
  }

  document.addEventListener("htmx:afterSwap", kiem);
  kiem();
})();
