/* On iPhone and iPad the browser game sends people to the App Store, so its Play buttons say so.
   Crawlers and ?web=1 visitors keep the original text and links. */
(function () {
  try {
    var ua = navigator.userAgent || "";
    if (/bot|crawl|spider|slurp|mediapartners|google-|lighthouse|preview/i.test(ua)) return;
    if (window.sessionStorage && sessionStorage.getItem("curio-web") === "1") return;
    var ios = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    if (!ios) return;
    var STORE = "https://apps.apple.com/app/id6838385970";
    document.querySelectorAll("a[data-play]").forEach(function (a) {
      if (a.hasAttribute("data-play-hide")) { (a.closest("li") || a).hidden = true; return; }
      a.href = STORE;
      if (a.dataset.iosText) a.textContent = a.dataset.iosText;
      a.querySelectorAll("[data-ios-text]").forEach(function (el) { el.textContent = el.dataset.iosText; });
    });
  } catch (e) {}
})();
