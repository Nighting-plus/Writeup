/* 轻量动效：滚动进场 + 图片淡入 + 导航高亮。无依赖、无框架。 */
(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 1) 滚动进场：标题 / 列表 / 表格进入视口后上浮出现 */
  function collectRevealTargets() {
    var nodes = document.querySelectorAll(
      ".content h2, .content h3, .content ul, .content ol, .content table, .content blockquote, .content .cards"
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
      { rootMargin: "0px 0px -8% 0px", threshold: 0.06 }
    );
    nodes.forEach(function (n) { io.observe(n); });
  }

  /* 2) 图片：进入视口淡入上浮，点击看原图 */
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
      { rootMargin: "140px 0px", threshold: 0.01 }
    );

    imgs.forEach(function (img) {
      if (img.complete) {
        setTimeout(function () { img.classList.add("is-in"); }, 50);
      } else {
        img.addEventListener("load", function () { io.observe(img); }, { once: true });
        io.observe(img);
      }
      img.addEventListener("click", function () {
        window.open(img.src, "_blank", "noopener");
      });
    });
  }

  /* 3) 顶部导航：高亮当前栏目 */
  function markActiveNav() {
    var path = location.pathname.toLowerCase();
    var home = document.querySelector('.nav a[data-nav="home"]');
    var spark = document.querySelector('.nav a[data-nav="spark"]');
    if (path.indexOf("spark") >= 0) {
      if (spark) spark.classList.add("active");
    } else if (home) {
      home.classList.add("active");
    }
  }

  /* 4) 兜底：已经可见但没被观察到的元素，别留成隐形 */
  function revealAllVisible() {
    document.querySelectorAll(".reveal:not(.is-in)").forEach(function (n) {
      if (n.getBoundingClientRect().top < window.innerHeight) n.classList.add("is-in");
    });
  }

  function boot() {
    observe(collectRevealTargets());
    observeImages();
    markActiveNav();
    window.addEventListener("load", revealAllVisible, { once: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
