// Lite YouTube embed: a thumbnail link that becomes the player on click.
// Without JavaScript the link goes to YouTube. No third-party request is made until someone presses play.
(function () {
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".yt-lite");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    e.preventDefault();
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(a.dataset.id) + "?autoplay=1&rel=0&playsinline=1";
    f.title = a.dataset.title || "Video";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    f.width = 640; f.height = 360;
    f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    a.replaceWith(f);
  });
})();
