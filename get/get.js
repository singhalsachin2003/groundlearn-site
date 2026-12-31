(function () {
  var d = document.documentElement.dataset;
  var ua = navigator.userAgent || "";
  // iPadOS Safari sends a Mac user agent, so a Mac with a touch screen is an iPad.
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/.test(ua);
  var play = d.android, store = d.ios;
  // ?src=<value> (e.g. in-app shares) becomes a Play install referrer and an App Store
  // campaign, so both stores can attribute the install to that source.
  // ?src=web-<page>, or a visit from one of our own sites, counts as the website. A plain link
  // opened from anywhere else (a share, the QR code) counts as "get-link".
  var src = /[?&]src=([^&#]*)/.exec(location.search);
  var own = /^https:\/\/([a-z0-9-]+\.)?groundlearn\.com(\/|$)/.test(document.referrer || "");
  var value = own ? "website" : "get-link", medium = "web", campaign = "get";
  if (src && src[1]) {
    try { value = decodeURIComponent(src[1].replace(/\+/g, " ")); } catch (e) { value = src[1]; }
    if (/^web-/.test(value)) { campaign = value.slice(4); value = "website"; }
    else { medium = "app"; campaign = ""; }
  }
  // Only a store link can carry one.
  if (play && /^https:\/\/play\.google\.com\//.test(play)) {
    play += (play.indexOf("?") < 0 ? "?" : "&") + "referrer=" +
      encodeURIComponent("utm_source=" + value + "&utm_medium=" + medium + (campaign ? "&utm_campaign=" + campaign : ""));
  }
  var appId = /^https:\/\/apps\.apple\.com\/app\/id(\d+)$/.exec(store || "");
  if (appId) {
    store = "https://apps.apple.com/app/apple-store/id" + appId[1] + "?pt=129851090&ct=" +
      encodeURIComponent(value.slice(0, 30)) + "&mt=8";
  }
  // A computer goes to the app's website, unless it just came from there: then on to Google Play.
  var back = d.site && (document.referrer || "").indexOf(d.site) === 0;
  var to = ios ? store : android ? (play || d.site + "#android") : (back && play) || d.site;
  if (to) location.replace(to);
})();
