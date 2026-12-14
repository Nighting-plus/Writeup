/* Three.js 3D 星场：多层星点、星云辉光、亮星闪烁、流星、鼠标视差。 */
(function () {
  "use strict";

  if (!window.THREE) return;

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var isMobile = window.matchMedia("(max-width: 768px)").matches;

  var renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      alpha: true,
      antialias: true,
      powerPreference: "high-performance"
    });
  } catch (e) {
    return;
  }

  var canvas = renderer.domElement;
  canvas.id = "starfield";
  canvas.setAttribute("aria-hidden", "true");
  document.body.appendChild(canvas);

  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.1, 1600);
  camera.position.set(0, 0, 120);

  var clock = new THREE.Clock();
  var raf = 0;
  var mouse = { x: 0, y: 0 };
  var scrollY = window.scrollY;
  var starGroup = new THREE.Group();
  var nebulaGroup = new THREE.Group();
  var brightStars = [];
  var shootingStars = [];
  var nextShot = 6 + Math.random() * 6;
  var elapsed = 0;

  scene.add(starGroup);
  scene.add(nebulaGroup);

  function makeStarTexture() {
    var c = document.createElement("canvas");
    c.width = c.height = 64;
    var g = c.getContext("2d");
    var grad = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    grad.addColorStop(0, "rgba(255,255,255,1)");
    grad.addColorStop(0.12, "rgba(255,255,255,0.95)");
    grad.addColorStop(0.32, "rgba(191,219,254,0.45)");
    grad.addColorStop(1, "rgba(125,211,252,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(c);
  }

  function makeNebulaTexture(inner, middle) {
    var c = document.createElement("canvas");
    c.width = c.height = 256;
    var g = c.getContext("2d");
    var grad = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grad.addColorStop(0, inner);
    grad.addColorStop(0.28, middle);
    grad.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 256, 256);
    return new THREE.CanvasTexture(c);
  }

  function makeShootingTexture() {
    var c = document.createElement("canvas");
    c.width = 256;
    c.height = 32;
    var g = c.getContext("2d");
    var grad = g.createLinearGradient(0, 0, 256, 0);
    grad.addColorStop(0, "rgba(255,255,255,0)");
    grad.addColorStop(0.72, "rgba(125,211,252,0.35)");
    grad.addColorStop(0.94, "rgba(255,255,255,0.95)");
    grad.addColorStop(1, "rgba(255,255,255,1)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 256, 32);
    return new THREE.CanvasTexture(c);
  }

  var starTexture = makeStarTexture();
  var shootingTexture = makeShootingTexture();

  function buildStarLayer(count, size, opacity, spread, depth) {
    var positions = new Float32Array(count * 3);
    var colors = new Float32Array(count * 3);
    var palette = [
      new THREE.Color("#dbeafe"),
      new THREE.Color("#7dd3fc"),
      new THREE.Color("#c4b5fd"),
      new THREE.Color("#f0abfc"),
      new THREE.Color("#ffffff")
    ];

    for (var i = 0; i < count; i++) {
      var i3 = i * 3;
      positions[i3] = (Math.random() - 0.5) * spread;
      positions[i3 + 1] = (Math.random() - 0.5) * spread * 0.62;
      positions[i3 + 2] = -Math.random() * depth;

      var col = palette[Math.floor(Math.random() * palette.length)];
      var strength = 0.55 + Math.random() * 0.45;
      colors[i3] = col.r * strength;
      colors[i3 + 1] = col.g * strength;
      colors[i3 + 2] = col.b * strength;
    }

    var geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));

    var material = new THREE.PointsMaterial({
      size: size,
      map: starTexture,
      transparent: true,
      opacity: opacity,
      vertexColors: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      sizeAttenuation: true
    });

    var points = new THREE.Points(geometry, material);
    starGroup.add(points);
    return points;
  }

  function buildNebula() {
    var specs = [
      { x: -180, y: 70, z: -420, scale: 520, color: "#1d4ed8", opacity: 0.16 },
      { x: 210, y: -80, z: -520, scale: 620, color: "#7c3aed", opacity: 0.13 },
      { x: 40, y: 150, z: -640, scale: 720, color: "#0ea5e9", opacity: 0.09 },
      { x: -260, y: -160, z: -700, scale: 580, color: "#a21caf", opacity: 0.08 }
    ];

    specs.forEach(function (s) {
      var texture = makeNebulaTexture(
        "rgba(255,255,255,0.9)",
        s.color
      );
      var material = new THREE.SpriteMaterial({
        map: texture,
        color: s.color,
        transparent: true,
        opacity: s.opacity,
        depthWrite: false,
        blending: THREE.AdditiveBlending
      });
      var sprite = new THREE.Sprite(material);
      sprite.position.set(s.x, s.y, s.z);
      sprite.scale.set(s.scale, s.scale, 1);
      nebulaGroup.add(sprite);
    });
  }

  function buildBrightStars() {
    var count = isMobile ? 18 : 34;
    for (var i = 0; i < count; i++) {
      var material = new THREE.SpriteMaterial({
        map: starTexture,
        color: i % 3 === 0 ? "#c4b5fd" : "#bae6fd",
        transparent: true,
        opacity: 0.7 + Math.random() * 0.3,
        depthWrite: false,
        blending: THREE.AdditiveBlending
      });
      var sprite = new THREE.Sprite(material);
      sprite.position.set(
        (Math.random() - 0.5) * 520,
        (Math.random() - 0.5) * 300,
        -80 - Math.random() * 360
      );
      var scale = 2.5 + Math.random() * 4.5;
      sprite.scale.set(scale, scale, 1);
      sprite.userData.baseOpacity = material.opacity;
      sprite.userData.phase = Math.random() * Math.PI * 2;
      sprite.userData.speed = 0.6 + Math.random() * 1.4;
      starGroup.add(sprite);
      brightStars.push(sprite);
    }
  }

  function spawnShootingStar() {
    var material = new THREE.SpriteMaterial({
      map: shootingTexture,
      color: "#e0f2fe",
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: THREE.AdditiveBlending
    });
    var sprite = new THREE.Sprite(material);
    sprite.position.set(
      160 + Math.random() * 180,
      80 + Math.random() * 120,
      -120 - Math.random() * 160
    );
    sprite.scale.set(34 + Math.random() * 22, 1.4, 1);
    sprite.material.rotation = -0.42;
    scene.add(sprite);
    shootingStars.push({
      sprite: sprite,
      vx: -2.4 - Math.random() * 1.8,
      vy: -0.9 - Math.random() * 0.8,
      life: 0,
      maxLife: 1.4 + Math.random() * 0.8
    });
  }

  function resize() {
    var w = window.innerWidth;
    var h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isMobile ? 1.5 : 2));
    renderer.setSize(w, h);
  }

  function animate() {
    var delta = Math.min(clock.getDelta(), 0.05);
    elapsed += delta;

    starGroup.rotation.y += delta * 0.008;
    starGroup.rotation.x = Math.sin(elapsed * 0.05) * 0.025;

    camera.position.x += (mouse.x * 3.2 - camera.position.x) * 0.025;
    camera.position.y += (-mouse.y * 2.2 - camera.position.y) * 0.025;
    camera.position.z = 120 + Math.min(scrollY * 0.012, 26);
    camera.lookAt(0, 0, -40);

    nebulaGroup.rotation.z += delta * 0.0015;

    brightStars.forEach(function (s) {
      var d = s.userData;
      s.material.opacity = d.baseOpacity + Math.sin(elapsed * d.speed + d.phase) * 0.22;
      var pulse = 1 + Math.sin(elapsed * d.speed * 0.7 + d.phase) * 0.08;
      s.scale.x = s.scale.y = (2.5 + (d.phase / Math.PI) * 4.5) * pulse;
    });

    if (elapsed > nextShot) {
      spawnShootingStar();
      nextShot = elapsed + 7 + Math.random() * 9;
    }

    for (var i = shootingStars.length - 1; i >= 0; i--) {
      var sh = shootingStars[i];
      sh.life += delta;
      sh.sprite.position.x += sh.vx * delta * 22;
      sh.sprite.position.y += sh.vy * delta * 22;
      var t = sh.life / sh.maxLife;
      sh.sprite.material.opacity = t < 0.18 ? t / 0.18 : Math.max(0, 1 - (t - 0.18) / 0.82);
      if (t >= 1) {
        scene.remove(sh.sprite);
        sh.sprite.material.dispose();
        shootingStars.splice(i, 1);
      }
    }

    renderer.render(scene, camera);
    raf = requestAnimationFrame(animate);
  }

  function start() {
    cancelAnimationFrame(raf);
    if (reduce) {
      renderer.render(scene, camera);
      return;
    }
    clock.start();
    raf = requestAnimationFrame(animate);
  }

  window.addEventListener("resize", resize, { passive: true });
  window.addEventListener("mousemove", function (e) {
    mouse.x = (e.clientX / window.innerWidth - 0.5) * 2;
    mouse.y = (e.clientY / window.innerHeight - 0.5) * 2;
  }, { passive: true });
  window.addEventListener("scroll", function () {
    scrollY = window.scrollY;
  }, { passive: true });

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      cancelAnimationFrame(raf);
    } else {
      start();
    }
  });

  var farCount = isMobile ? 900 : 1800;
  var nearCount = isMobile ? 260 : 520;
  buildStarLayer(farCount, 1.25, 0.72, 760, 520);
  buildStarLayer(nearCount, 2.15, 0.9, 520, 300);
  buildNebula();
  buildBrightStars();
  resize();
  start();
})();
