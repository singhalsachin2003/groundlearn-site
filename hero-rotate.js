/* Hero chips cycle through one line per app. Without JavaScript, or with reduced motion, the first line stays. */
(function () {
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var STEP = 4000;
  document.querySelectorAll(".chip[data-rotate]").forEach(function (chip) {
    var items = chip.querySelectorAll(".ri"), dot = chip.querySelector("i"), n = 0, paused = false;
    if (items.length < 2) return;
    function show(k) {
      items[n].classList.remove("on"); n = k % items.length; items[n].classList.add("on");
      if (dot && items[n].dataset.c) dot.style.background = items[n].dataset.c;
    }
    chip.addEventListener("mouseenter", function () { paused = true; });
    chip.addEventListener("mouseleave", function () { paused = false; });
    setTimeout(function () { setInterval(function () { if (!paused && !document.hidden) show(n + 1); }, STEP); }, +chip.dataset.rotate || 0);
  });
})();
