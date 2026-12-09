(function () {
  var d = document.documentElement.dataset;
  var ua = navigator.userAgent || "";
  // iPadOS Safari sends a Mac user agent, so a Mac with a touch screen is an iPad.
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/.test(ua);
  var to = ios ? d.ios : android ? (d.android || d.site + "#android") : d.site;
  if (to) location.replace(to);
})();
