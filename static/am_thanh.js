// Âm thanh chung: hiệu ứng (nút, chuyển cảnh, thưởng) và tiếng môi trường lặp theo nơi đang đứng.
// Tệp ở static/am_thanh/ (tạo bằng tao_am_thanh_bo_sung.py). Muốn đổi tiếng thì chép đè cùng tên.
window.AmThanh = (() => {
  const goc = document.body.dataset.amThanh;
  const doc = (k, macDinh) => { try { const v = localStorage.getItem(k); return v === null ? macDinh : v; } catch { return macDinh; } };
  const ghi = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  let tat = doc("tat_tieng", "0") === "1";
  const muc = { hieu_ung: +doc("am_hieu_ung", 80), moi_truong: +doc("am_moi_truong", 50) };
  const kho = {}, henGio = new Set();
  let nenTen = "", nenHienTai = null;

  const lay = (ten, lap) => kho[ten] || (kho[ten] = new Howl({ src: [goc + ten + ".wav"], loop: !!lap }));

  // to: độ to riêng của tiếng (0..1); tre: chờ bao nhiêu giây mới phát.
  const phat = (ten, { to = 0.7, tre = 0 } = {}) => {
    if (tat || !window.Howl) return;
    const chay = () => { const h = lay(ten); h.volume(to * muc.hieu_ung / 100); h.play(); };
    if (!tre) return chay();
    const id = setTimeout(() => { henGio.delete(id); chay(); }, tre * 1000);
    henGio.add(id);
  };
  // Cắt các hiệu ứng đang kêu (gacha dùng khi bỏ qua), giữ tiếng môi trường.
  const dung = () => {
    henGio.forEach(clearTimeout); henGio.clear();
    Object.values(kho).forEach((h) => { if (!h.loop()) h.stop(); });
  };

  const toNen = () => 0.6 * muc.moi_truong / 100;
  const nen = (ten) => {
    nenTen = ten;
    if (!window.Howl) return;
    const moi = !tat && ten ? lay("moi_truong/" + ten, true) : null;
    if (moi === nenHienTai) return;
    const cu = nenHienTai;
    nenHienTai = moi;
    if (cu) {  // mờ dần rồi tắt, trừ khi trong lúc đó lại quay về đúng tiếng này
      cu.off("fade");
      cu.once("fade", () => { if (nenHienTai !== cu) cu.stop(); });
      cu.fade(cu.volume(), 0, 600);
    }
    if (moi) {
      moi.off("fade");
      if (!moi.playing()) { moi.volume(0); moi.play(); }
      moi.fade(moi.volume(), toNen(), 900);
    }
  };
  document.addEventListener("visibilitychange", () => {
    if (!nenHienTai) return;
    if (document.hidden) nenHienTai.pause(); else if (!nenHienTai.playing()) nenHienTai.play();
  });

  // --- Cài Đặt: nút bật/tắt và hai thanh âm lượng ---
  const veNut = () => {
    const nut = document.getElementById("tat-tieng");
    if (nut) { nut.textContent = "Âm thanh: " + (tat ? "tắt" : "bật"); nut.setAttribute("aria-pressed", String(tat)); }
    document.querySelectorAll("[data-am-muc]").forEach((x) => { x.value = muc[x.dataset.amMuc]; });
  };
  document.addEventListener("input", (e) => {
    const k = e.target.dataset?.amMuc;
    if (!k) return;
    muc[k] = +e.target.value;
    ghi("am_" + k, muc[k]);
    if (k === "moi_truong") nenHienTai?.volume(toNen());
  });
  document.addEventListener("change", (e) => { if (e.target.dataset?.amMuc === "hieu_ung") phat("ui/xac_nhan"); });

  // --- Tiếng khi bấm: luật khớp đầu tiên được dùng ---
  const LUAT = [
    ["a[data-chuyen-canh]", "chuyen_canh/la"],
    [".tk-nac.khoa", "chuyen_canh/cua_da"],
    [".tk-nac, .tk-thang", "chuyen_canh/cau_thang"],
    [".v-tkc", "chuyen_canh/cua_go", "chuyen_canh/may"],
    [".noi.cong", "chuyen_canh/truyen_tong"],
    ['[hx-post*="/cam-dia"]', "thuong/pha_cam_che"],
    ['[hx-post*="/khao-hach"]', "thuong/chuong_tong_mon"],
    ['a.nut-la[href="/ban-do"]', "chuyen_canh/mo_ban_do", "chuyen_canh/may"],
    ["[data-may]", "chuyen_canh/may"],
    [".tabs a", "ui/doi_tab"],
    ["[data-tk-trang]", "ui/lat_trang"],
    ["[data-tk-i], [data-nv-i], [data-dv-i], [data-mo-bang]", "ui/mo_bang"],
    ["[data-tk-dong], [data-dv-dong], [data-dong-bang], [data-nv-lui]", "ui/huy"],
    [".primary", "ui/xac_nhan"],
    ["button, a, summary, [role=button], input[type=checkbox]", "ui/bam"],
  ];
  document.addEventListener("click", (e) => {
    if (e.target.closest("#tat-tieng")) {
      tat = !tat;
      ghi("tat_tieng", tat ? "1" : "0");
      veNut();
      if (tat) { dung(); nen(nenTen); } else { nen(nenTen); phat("ui/xac_nhan"); }
      return;
    }
    if (e.target.classList?.contains("nv-popup")) return phat("ui/huy");  // bấm nền tối để đóng
    for (const [chon, ...ten] of LUAT) {
      const el = e.target.closest(chon);
      if (!el) continue;
      if (!el.disabled) ten.forEach((t) => phat(t, { to: t.startsWith("ui/") ? 0.5 : 0.7 }));
      return;
    }
  }, true);
  let dangRe = null;
  document.addEventListener("pointerover", (e) => {
    const el = e.pointerType === "mouse" ? e.target.closest("button, a, .canh-vung") : null;
    if (el === dangRe) return;
    dangRe = el;
    // chỉ kêu sau khi người dùng đã bấm lần đầu (trình duyệt khóa âm thanh), tránh dồn tiếng chờ
    if (el && !el.disabled && window.Howler?.ctx?.state === "running") phat("ui/re_chuot", { to: 0.3 });
  });

  // --- Kết quả từ máy chủ (sau khi htmx thay nội dung) ---
  const LOI = /^(Không|Chưa|Đang|Cần|Khác|Hãy|Lựa chọn|Địa phẩm|Cổng này|Nơi này|Pháp bảo bản mệnh|Câu chuyện này|Cấm Địa lúc|Công pháp này|Hiện không|Bước này|Sự kiện này|Món này|Bạn (đã|chưa)|Ngươi (đã|đang)|Đã đeo đủ|Động Phủ đã)/;
  const ketQua = (duong) => {
    const hu = document.querySelector("[data-hieu-ung]")?.dataset.hieuUng || "";
    const tin = document.querySelector(".toast")?.textContent.trim() || "";
    if (hu === "hap_thu") phat("hap_thu");
    else if (hu === "len_tang") { phat("hap_thu"); phat("tu_luyen/len_tang", { tre: 0.3 }); }
    else if (hu === "dot_pha") { phat("tu_luyen/loi_kiep"); phat("dot_pha", { tre: 1.6 }); }
    else if (hu === "co_duyen") phat(duong.includes("/nhiem-vu") ? "thuong/xong_nhiem_vu" : "thuong/co_duyen_thuong");
    else if (hu === "thang_chuc") phat("thuong/thang_chuc", { tre: 0.8 });
    else if (hu === "mua") {
      phat(/\/(tang-kinh|cong-phap)\//.test(duong) ? "thuong/linh_ngo"
        : /\/ban\//.test(duong) ? "thuong/linh_thach"
        : /\/(viec-vat|bao-kho|ban-menh|tran-tong)/.test(duong) ? "thuong/cong_hien"
        : duong.includes("/khao-hach") ? "thuong/xong_nhiem_vu" : "mua");
    } else if (hu) return;  // ra1..ra5: gacha.js tự lo
    else if (duong.includes("/dot-pha") && !LOI.test(tin)) { phat("tu_luyen/loi_kiep"); phat("tu_luyen/dot_pha_truot", { tre: 1.6 }); }
    else if (LOI.test(tin)) phat("ui/loi");
    else if (tin.startsWith("Đã trang bị")) phat("tu_luyen/deo_phap_bao");
    else if (tin.startsWith("Đã tháo")) phat("tu_luyen/thao_phap_bao");
    else if (tin.startsWith("Đã bố trí")) phat("du_phong/tran_phap");
    else if (tin.startsWith("Đã dùng")) phat("tu_luyen/uong_dan");
    else if (duong.includes("/nhiem-vu")) phat("thuong/nhan_nhiem_vu");
  };

  const nenTheoTrang = () => nen(document.querySelector("[data-nen]")?.dataset.nen || "");
  document.body.addEventListener("htmx:afterSwap", (e) => {
    veNut();
    nenTheoTrang();
    // chỉ báo kết quả cho yêu cầu gửi đi (POST), không lặp lại khi chuyển trang
    const r = e.detail.requestConfig;
    if (r?.verb === "post") ketQua(r.path);
  });
  veNut();
  nenTheoTrang();

  return { phat, dung, nen };
})();
