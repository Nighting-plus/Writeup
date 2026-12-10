/* 轻量动效：图片/标题滚动进场 + 图片点击放大。无依赖、无框架。 */
(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 1) 滚动进场：给标题和列表项加 .reveal，进入视口后上浮出现 */
  function collectRevealTargets() {
    var nodes = document.querySelectorAll(
      ".content h2, .content h3, .content ul, .content ol, .content table, .content blockquote"
    );
    nodes.forEach(function (n) { n.classList.add("reveal"); });
    return nodes;
  }

  function observe(nodes) {
    if (!nodes.length) return;
    if (reduce || !("IntersectionObserver" in window)) {
      nodes.forEach(function (n) { n.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add("is-in");
            io.unobserve(e.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    nodes.forEach(function (n) { io.observe(n); });
  }

  /* 2) 图片：进入视口淡入上浮 */
  function observeImages() {
    var imgs = Array.prototype.slice.call(document.querySelectorAll(".content img"));
    if (!imgs.length) return;

    if (reduce || !("IntersectionObserver" in window)) {
      imgs.forEach(function (i) { i.classList.add("is-in"); });
      return;
    }

    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add("is-in");
            io.unobserve(e.target);
          }
        });
      },
      { rootMargin: "120px 0px", threshold: 0.01 }
    );

    imgs.forEach(function (img) {
      if (img.complete) {
        /* 已在缓存里：给一点点延迟，避免和页面动画抢 */
        setTimeout(function () { img.classList.add("is-in"); }, 60);
      } else {
        img.addEventListener("load", function () { io.observe(img); }, { once: true });
        io.observe(img);
      }
      img.addEventListener("click", function () { window.open(img.src, "_blank", "noopener"); });
    });
  }

  /* 3) 从页内锚点/返回时，恢复被 reveal 隐藏的元素 */
  function revealAllVisible() {
    document.querySelectorAll(".reveal:not(.is-in)").forEach(function (n) {
      var r = n.getBoundingClientRect();
      if (r.top < window.innerHeight) n.classList.add("is-in");
    });
  }

  function boot() {
    observe(collectRevealTargets());
    observeImages();
    window.addEventListener("load", revealAllVisible, { once: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
