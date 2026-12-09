/* The "Get the apps" picker is a <details>, so it works without JavaScript. This closes it on an outside click or Escape. */
(function () {
  var d = document.querySelector("details.getpick");
  if (!d) return;
  document.addEventListener("click", function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && d.open) { d.open = false; var s = d.querySelector("summary"); if (s) s.focus(); }
  });
})();
