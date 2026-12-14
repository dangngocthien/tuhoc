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
