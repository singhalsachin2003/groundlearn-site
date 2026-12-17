(function () {
  var d = document.documentElement.dataset;
  var ua = navigator.userAgent || "";
  // iPadOS Safari sends a Mac user agent, so a Mac with a touch screen is an iPad.
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/.test(ua);
  var play = d.android;
  // ?src=<value> (e.g. in-app shares) becomes a Play install referrer, so Play
  // Console's acquisition report can attribute the install to that source.
  var src = /[?&]src=([^&#]*)/.exec(location.search);
  // Only a Play Store link can carry one; LogiCubed points at its own site.
  if (play && /^https:\/\/play\.google\.com\//.test(play) && src && src[1]) {
    var value;
    try { value = decodeURIComponent(src[1].replace(/\+/g, " ")); } catch (e) { value = src[1]; }
    // ?src=web-<page> comes from a link on groundlearn.com: report it as web traffic from that page.
    var medium = "app", campaign = "";
    if (/^web-/.test(value)) { campaign = value.slice(4); value = "groundlearn"; medium = "web"; }
    play += (play.indexOf("?") < 0 ? "?" : "&") + "referrer=" +
      encodeURIComponent("utm_source=" + value + "&utm_medium=" + medium + (campaign ? "&utm_campaign=" + campaign : ""));
  }
  var to = ios ? d.ios : android ? (play || d.site + "#android") : d.site;
  if (to) location.replace(to);
})();
