/* 自定义点击冲击波：中心闪光 + 扩散光环 + 彩色粒子。无外部依赖。 */
(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) return;

  var canvas = document.createElement("canvas");
  canvas.id = "click-fx";
  canvas.setAttribute("aria-hidden", "true");
  document.body.appendChild(canvas);

  var ctx = canvas.getContext("2d");
  if (!ctx) return;

  var w = window.innerWidth;
  var h = window.innerHeight;
  var dpr = Math.min(window.devicePixelRatio || 1, 2);
  var bursts = [];
  var raf = 0;
  var running = false;
  var palette = ["#7dd3fc", "#a78bfa", "#f0abfc", "#ffffff", "#38bdf8"];

  function resize() {
    w = window.innerWidth;
    h = window.innerHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function spawn(x, y) {
    if (bursts.length > 10) bursts.shift();

    var particles = [];
    var count = window.matchMedia("(max-width: 768px)").matches ? 18 : 30;
    for (var i = 0; i < count; i++) {
      var angle = (Math.PI * 2 * i) / count + Math.random() * 0.28;
      var speed = 1.4 + Math.random() * 5.2;
      particles.push({
        x: x,
        y: y,
        px: x,
        py: y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        life: 1,
        decay: 0.012 + Math.random() * 0.018,
        size: 0.8 + Math.random() * 2.2,
        color: palette[Math.floor(Math.random() * palette.length)]
      });
    }

    bursts.push({
      x: x,
      y: y,
      age: 0,
      duration: 0.72,
      particles: particles,
      hue: palette[Math.floor(Math.random() * palette.length)]
    });

    if (!running) {
      running = true;
      raf = requestAnimationFrame(draw);
    }
  }

  function draw() {
    ctx.clearRect(0, 0, w, h);
    ctx.globalCompositeOperation = "lighter";

    for (var i = bursts.length - 1; i >= 0; i--) {
      var b = bursts[i];
      b.age += 1 / 60;
      var t = b.age / b.duration;

      if (t >= 1) {
        bursts.splice(i, 1);
        continue;
      }

      /* 中心闪光 */
      var flash = ctx.createRadialGradient(b.x, b.y, 0, b.x, b.y, 26 + t * 34);
      flash.addColorStop(0, "rgba(255,255,255," + (1 - t) * 0.55 + ")");
      flash.addColorStop(0.25, b.hue + "66");
      flash.addColorStop(1, "rgba(125,211,252,0)");
      ctx.fillStyle = flash;
      ctx.beginPath();
      ctx.arc(b.x, b.y, 28 + t * 36, 0, Math.PI * 2);
      ctx.fill();

      /* 扩散光环 */
      ctx.beginPath();
      ctx.arc(b.x, b.y, 6 + t * 64, 0, Math.PI * 2);
      ctx.strokeStyle = b.hue;
      ctx.globalAlpha = (1 - t) * 0.75;
      ctx.lineWidth = 1.8 * (1 - t) + 0.2;
      ctx.stroke();
      ctx.globalAlpha = 1;

      /* 彩色粒子与短拖尾 */
      for (var j = 0; j < b.particles.length; j++) {
        var p = b.particles[j];
        p.px = p.x;
        p.py = p.y;
        p.x += p.vx;
        p.y += p.vy;
        p.vx *= 0.965;
        p.vy = p.vy * 0.965 + 0.018;
        p.life -= p.decay;

        if (p.life <= 0) continue;

        ctx.beginPath();
        ctx.moveTo(p.px, p.py);
        ctx.lineTo(p.x, p.y);
        ctx.strokeStyle = p.color;
        ctx.globalAlpha = Math.max(0, p.life) * 0.9;
        ctx.lineWidth = p.size;
        ctx.lineCap = "round";
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size * 0.7, 0, Math.PI * 2);
        ctx.fillStyle = p.color;
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }

    ctx.globalCompositeOperation = "source-over";

    if (bursts.length) {
      raf = requestAnimationFrame(draw);
    } else {
      running = false;
      ctx.clearRect(0, 0, w, h);
    }
  }

  document.addEventListener("pointerdown", function (e) {
    if (e.button !== 0) return;
    var target = e.target;
    if (target && target.closest && target.closest("a, button, input, textarea, select, pre, code")) return;
    spawn(e.clientX, e.clientY);
  }, { passive: true });

  window.addEventListener("resize", resize, { passive: true });
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      cancelAnimationFrame(raf);
      running = false;
    }
  });

  resize();
})();
