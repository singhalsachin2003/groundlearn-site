/* Homepage motion: cards ease in as they arrive, numbers count up once, and each app's film plays only while it is on screen.
   Without JavaScript, or with reduced motion, the page stays still: posters instead of films, final numbers, no reveals. */
(function () {
  var cards = document.querySelectorAll(".a4");
  var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!("IntersectionObserver" in window) || still) {
    cards.forEach(function (c) { c.classList.add("in-view"); });
    return;
  }

  function countUp(el) {
    var m = /^(\d+)(\+?)$/.exec(el.textContent.trim());
    if (!m) return;
    var to = +m[1], plus = m[2], t0 = null, DUR = 900;
    el.style.minWidth = el.offsetWidth + "px";
    function tick(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / DUR), e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(to * e) + (k === 1 ? plus : "");
      if (k < 1) requestAnimationFrame(tick);
    }
    el.textContent = "0";
    requestAnimationFrame(tick);
  }

  var reveal = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      en.target.classList.add("in-view");
      var big = en.target.querySelector(".big b");
      if (big) countUp(big);
      reveal.unobserve(en.target);
    });
  }, { threshold: 0.2 });
  cards.forEach(function (c) { reveal.observe(c); });

  var vids = document.querySelectorAll("video[data-src]");
  var play = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      var v = en.target;
      if (en.isIntersecting && !document.hidden) {
        if (!v.getAttribute("src")) v.src = v.dataset.src;
        var p = v.play();
        if (p && p.catch) p.catch(function () {});
      } else {
        v.pause();
      }
    });
  }, { threshold: 0.35 });
  vids.forEach(function (v) { play.observe(v); });
  document.addEventListener("visibilitychange", function () { if (document.hidden) vids.forEach(function (v) { v.pause(); }); });
})();
