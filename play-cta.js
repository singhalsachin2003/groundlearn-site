/* On phones and tablets the browser game sends people to their app store, so its Play buttons say so.
   Crawlers and ?web=1 visitors keep the original text and links. */
(function () {
  try {
    var ua = navigator.userAgent || "";
    if (/bot|crawl|spider|slurp|mediapartners|google-|lighthouse|preview/i.test(ua)) return;
    if (window.sessionStorage && sessionStorage.getItem("curio-web") === "1") return;
    var ios = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    var android = /Android/.test(ua);
    if (!ios && !android) return;
    var STORE = ios ? "https://apps.apple.com/app/apple-store/id6838385970?pt=129851090&ct=website&mt=8" : "https://play.google.com/store/apps/details?id=com.groundlearn.curio&referrer=utm_source%3Dwebsite%26utm_medium%3Dweb%26utm_campaign%3Dlaunch";
    document.querySelectorAll("a[data-play]").forEach(function (a) {
      if (a.hasAttribute("data-play-hide")) { (a.closest("li") || a).hidden = true; return; }
      a.href = STORE;
      if (a.dataset.iosText) a.textContent = a.dataset.iosText;
      a.querySelectorAll("[data-ios-text]").forEach(function (el) { el.textContent = el.dataset.iosText; });
    });
  } catch (e) {}
})();
