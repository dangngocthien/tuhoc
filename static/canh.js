/* Cảnh toàn màn hình: mở/đóng bảng nhiệm vụ, chọn tờ nhiệm vụ. Dùng ủy quyền sự kiện nên vẫn chạy sau khi htmx thay nội dung. */
(function () {
  function bang() { return document.getElementById("nv-popup"); }
  function dongTo(p) { p.querySelectorAll("[data-nv-ct]").forEach(function (e) { e.hidden = true; }); }
  document.addEventListener("click", function (e) {
    var p = bang();
    if (!p) return;
    if (e.target.closest("[data-mo-bang]")) { p.hidden = false; return; }
    if (e.target.closest("[data-dong-bang]") || e.target === p) { dongTo(p); p.hidden = true; return; }
    if (e.target.closest("[data-nv-lui]")) { dongTo(p); return; }
    var to = e.target.closest("[data-nv-i]");
    if (to) {
      dongTo(p);
      var ct = p.querySelector('[data-nv-ct="' + to.getAttribute("data-nv-i") + '"]');
      if (ct) ct.hidden = false;
    }
  });
  document.addEventListener("keydown", function (e) {
    var p = bang();
    if (e.key !== "Escape" || !p || p.hidden) return;
    var mo = p.querySelector("[data-nv-ct]:not([hidden])");
    if (mo) { dongTo(p); } else { p.hidden = true; }
  });
})();

/* Diễn Võ Trường: bấm đối thủ trên lôi đài thì mở thẻ chi tiết. */
(function () {
  function popup() { return document.getElementById("dv-popup"); }
  function dong(p) { p.querySelectorAll("[data-dv-ct]").forEach(function (e) { e.hidden = true; }); p.hidden = true; }
  document.addEventListener("click", function (e) {
    var p = popup();
    if (!p) return;
    if (e.target.closest("[data-dv-dong]") || e.target === p) { dong(p); return; }
    var d = e.target.closest("[data-dv-i]");
    if (d) {
      var ct = p.querySelector('[data-dv-ct="' + d.getAttribute("data-dv-i") + '"]');
      if (ct) { ct.hidden = false; p.hidden = false; }
    }
  });
  document.addEventListener("keydown", function (e) {
    var p = popup();
    if (e.key === "Escape" && p && !p.hidden) dong(p);
  });
})();
